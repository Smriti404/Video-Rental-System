from __future__ import annotations

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from app.catalog.forms import GenreForm, MovieForm, StockAuditForm
from app.catalog.models import Genre, Movie, StockAdjustment
from app.orders.models import Notification, Order, OrderItem


@staff_member_required
def dashboard_home(request: HttpRequest) -> HttpResponse:
    stats = {
        "movies": Movie.objects.count(),
        "orders": Order.objects.count(),
        "users": User.objects.count(),
        "low_stock": Movie.objects.filter(stock__lte=2).count(),
    }
    recent_orders = Order.objects.select_related("user").order_by("-created_at")[:10]
    return render(request, "dashboard/home.html", {"stats": stats, "recent_orders": recent_orders})


@staff_member_required
def movies_list(request: HttpRequest) -> HttpResponse:
    movies = Movie.objects.all().prefetch_related("genres")
    return render(request, "dashboard/movies_list.html", {"movies": movies})


@staff_member_required
def movie_add(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f"Movie '{movie.title}' created.")
            return redirect("dashboard:movies_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = MovieForm()
    return render(request, "dashboard/movie_form.html", {"form": form, "mode": "add"})


@staff_member_required
def movie_edit(request: HttpRequest, pk: int) -> HttpResponse:
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f"Movie '{movie.title}' updated.")
            return redirect("dashboard:movies_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = MovieForm(instance=movie)
    return render(request, "dashboard/movie_form.html", {"form": form, "mode": "edit", "movie": movie})


@staff_member_required
def movie_delete(request: HttpRequest, pk: int) -> HttpResponse:
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.info(request, f"Movie '{title}' deleted.")
        return redirect("dashboard:movies_list")
    return render(request, "dashboard/movie_delete.html", {"movie": movie})


@staff_member_required
def genres_list(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = GenreForm(request.POST)
        if form.is_valid():
            genre = form.save()
            messages.success(request, f"Genre '{genre.name}' added.")
            return redirect("dashboard:genres_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = GenreForm()
    genres = Genre.objects.all()
    return render(request, "dashboard/genres_list.html", {"genres": genres, "form": form})


@staff_member_required
def orders_list(request: HttpRequest) -> HttpResponse:
    orders = Order.objects.select_related("user").order_by("-created_at").prefetch_related("items", "items__movie")
    return render(request, "dashboard/orders_list.html", {"orders": orders})


@staff_member_required
def orders_detail(request: HttpRequest, pk: int) -> HttpResponse:
    order = get_object_or_404(Order.objects.select_related("user").prefetch_related("items", "items__movie"), pk=pk)
    if request.method == "POST":
        # Admin can mark rental items returned.
        item_id = request.POST.get("return_item_id")
        if item_id:
            item = get_object_or_404(OrderItem.objects.select_related("movie"), pk=item_id, order=order)
            if item.is_rental and not item.returned_at:
                item.mark_returned()
                Notification.objects.create(
                    user=order.user,
                    title="Rental returned (admin)",
                    message=f"An admin marked '{item.movie.title}' as returned.",
                    related_order=order,
                )
                StockAdjustment.objects.create(
                    movie=item.movie,
                    delta=+item.quantity,
                    reason=f"Admin return for order #{order.pk}",
                    adjusted_by=request.user,
                )
                messages.success(request, "Marked as returned.")
        return redirect("dashboard:orders_detail", pk=order.pk)

    return render(request, "dashboard/orders_detail.html", {"order": order})


@staff_member_required
def users_list(request: HttpRequest) -> HttpResponse:
    users = User.objects.all().order_by("username")
    if request.method == "POST":
        user_id = request.POST.get("toggle_user_id")
        if user_id:
            u = get_object_or_404(User, pk=user_id)
            if u == request.user:
                messages.error(request, "You cannot deactivate yourself.")
            else:
                u.is_active = not u.is_active
                u.save(update_fields=["is_active"])
                Notification.objects.create(
                    user=u,
                    title="Account status updated",
                    message=f"Your account is now {'active' if u.is_active else 'inactive'}.",
                )
                messages.success(request, "User status updated.")
        return redirect("dashboard:users_list")

    return render(request, "dashboard/users_list.html", {"users": users})


@staff_member_required
@transaction.atomic
def stock_audit(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = StockAuditForm(request.POST)
        if form.is_valid():
            audit = form.save(commit=False)
            audit.audited_by = request.user
            movie = audit.movie
            old_stock = movie.stock
            audit.save()

            delta = int(audit.counted_stock) - int(old_stock)
            if delta != 0:
                movie.stock = audit.counted_stock
                movie.save(update_fields=["stock"])
                StockAdjustment.objects.create(
                    movie=movie,
                    delta=delta,
                    reason=f"Stock audit: {audit.note or 'counted adjustment'}",
                    adjusted_by=request.user,
                )
                messages.success(request, f"Stock updated by {delta} for '{movie.title}'.")
            else:
                messages.info(request, "No stock change needed.")
            return redirect("dashboard:stock_audit")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StockAuditForm()

    recent = StockAdjustment.objects.select_related("movie").order_by("-created_at")[:20]
    return render(request, "dashboard/stock_audit.html", {"form": form, "recent": recent})
