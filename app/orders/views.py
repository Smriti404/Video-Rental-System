from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from app.catalog.models import Movie, StockAdjustment

from .cart import Cart
from .forms import AddToCartForm, CartUpdateForm
from .models import Notification, Order, OrderItem


@login_required
def cart_add(request: HttpRequest, movie_slug: str) -> HttpResponse:
    movie = get_object_or_404(Movie, slug=movie_slug)
    if request.method != "POST":
        return redirect(movie.get_absolute_url())

    form = AddToCartForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Please correct the form errors.")
        return redirect(movie.get_absolute_url())

    cart = Cart(request)
    cart.add(
        movie=movie,
        quantity=form.cleaned_data["quantity"],
        order_type=form.cleaned_data["order_type"],
        rental_days=form.cleaned_data.get("rental_days"),
    )
    messages.success(request, f"Added '{movie.title}' to cart.")
    return redirect("orders:cart_detail")


@login_required
def cart_detail(request: HttpRequest) -> HttpResponse:
    cart = Cart(request)
    lines = list(cart.lines())
    return render(request, "orders/cart_detail.html", {"lines": lines})


@login_required
def cart_remove(request: HttpRequest, key: str) -> HttpResponse:
    Cart(request).remove(key=key)
    messages.info(request, "Removed item from cart.")
    return redirect("orders:cart_detail")


@login_required
def cart_update(request: HttpRequest, key: str) -> HttpResponse:
    if request.method != "POST":
        return redirect("orders:cart_detail")
    form = CartUpdateForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Invalid quantity.")
        return redirect("orders:cart_detail")
    Cart(request).set_quantity(key=key, quantity=form.cleaned_data["quantity"])
    return redirect("orders:cart_detail")


@login_required
@transaction.atomic
def checkout(request: HttpRequest) -> HttpResponse:
    cart = Cart(request)
    lines = list(cart.lines())
    if not lines:
        messages.info(request, "Your cart is empty.")
        return redirect("catalog:movie_list")

    if request.method == "POST":
        # Validate inventory before creating order.
        for line in lines:
            if line.movie.stock < line.quantity:
                messages.error(request, f"Not enough stock for '{line.movie.title}'.")
                return redirect("orders:cart_detail")

        order = Order.objects.create(user=request.user, status=Order.Status.COMPLETED)

        for line in lines:
            item = OrderItem(
                order=order,
                movie=line.movie,
                quantity=line.quantity,
                order_type=line.order_type,
                unit_price=line.unit_price,
                rental_days=line.rental_days,
            )
            item.set_due_date_if_needed()
            item.save()

            # Reduce stock immediately (simulated successful checkout).
            line.movie.stock -= line.quantity
            line.movie.save(update_fields=["stock"])
            StockAdjustment.objects.create(
                movie=line.movie,
                delta=-line.quantity,
                reason=f"Order #{order.pk} ({line.order_type.lower()})",
                adjusted_by=request.user,
            )

        Notification.objects.create(
            user=request.user,
            title="Order placed",
            message=f"Thanks! Your order #{order.pk} was placed on {timezone.now().date()}.",
            related_order=order,
        )
        cart.clear()
        messages.success(request, "Checkout complete. Your order has been placed.")
        return redirect("orders:order_detail", pk=order.pk)

    return render(request, "orders/checkout.html", {"lines": lines, "subtotal": cart.subtotal})


@login_required
def order_history(request: HttpRequest) -> HttpResponse:
    orders = Order.objects.filter(user=request.user).order_by("-created_at").prefetch_related("items", "items__movie")
    return render(request, "orders/order_history.html", {"orders": orders})


@login_required
def order_detail(request: HttpRequest, pk: int) -> HttpResponse:
    order = get_object_or_404(Order.objects.prefetch_related("items", "items__movie"), pk=pk, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order})


@login_required
def return_rental(request: HttpRequest, item_id: int) -> HttpResponse:
    item = get_object_or_404(OrderItem.objects.select_related("order", "movie"), pk=item_id, order__user=request.user)
    if request.method == "POST":
        if not item.is_rental:
            messages.error(request, "This item is not a rental.")
            return redirect("orders:order_detail", pk=item.order_id)
        if item.returned_at:
            messages.info(request, "This rental has already been returned.")
            return redirect("orders:order_detail", pk=item.order_id)

        item.mark_returned()
        Notification.objects.create(
            user=request.user,
            title="Rental returned",
            message=f"You returned '{item.movie.title}'. Thank you!",
            related_order=item.order,
        )
        messages.success(request, "Rental returned.")
    return redirect("orders:order_detail", pk=item.order_id)
