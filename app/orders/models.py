from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.db import models, transaction
from django.utils import timezone

from app.catalog.models import Movie


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Order #{self.pk} ({self.user.username})"

    @property
    def total(self) -> Decimal:
        return sum((item.line_total for item in self.items.all()), Decimal("0.00"))


class OrderItem(models.Model):
    class Type(models.TextChoices):
        RENT = "RENT", "Rent"
        PURCHASE = "PURCHASE", "Purchase"

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    movie = models.ForeignKey(Movie, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    order_type = models.CharField(max_length=20, choices=Type.choices)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    rental_days = models.PositiveIntegerField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.movie.title} x{self.quantity} ({self.order_type})"

    @property
    def line_total(self) -> Decimal:
        return (self.unit_price or Decimal("0.00")) * self.quantity

    @property
    def is_rental(self) -> bool:
        return self.order_type == self.Type.RENT

    @property
    def is_returned(self) -> bool:
        return self.is_rental and self.returned_at is not None

    def set_due_date_if_needed(self) -> None:
        if self.is_rental and self.due_date is None:
            days = int(self.rental_days or 3)
            self.due_date = timezone.now() + timedelta(days=days)

    @transaction.atomic
    def mark_returned(self) -> None:
        if not self.is_rental:
            return
        if self.returned_at is not None:
            return
        self.returned_at = timezone.now()
        self.save(update_fields=["returned_at"])
        # Returning a rental increases stock.
        self.movie.stock = models.F("stock") + self.quantity
        self.movie.save(update_fields=["stock"])


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=120)
    message = models.TextField()
    related_order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Notification({self.user.username}: {self.title})"
