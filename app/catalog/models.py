from __future__ import annotations

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


User = get_user_model()


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class Movie(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    genres = models.ManyToManyField(Genre, related_name="movies", blank=True)
    description = models.TextField(blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=Decimal("0.0"))
    stock = models.PositiveIntegerField(default=0)
    rental_price = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    purchase_price = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    poster = models.ImageField(upload_to="posters/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("catalog:movie_detail", kwargs={"slug": self.slug})

    def __str__(self) -> str:
        return self.title


class StockAdjustment(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="adjustments")
    delta = models.IntegerField()
    reason = models.CharField(max_length=255)
    adjusted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.movie.title}: {self.delta} ({self.reason})"


class StockAudit(models.Model):
    """Snapshot of stock count. When saved via audit workflow, can drive adjustments."""

    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="audits")
    counted_stock = models.PositiveIntegerField()
    note = models.CharField(max_length=255, blank=True)
    audited_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Audit({self.movie.title} -> {self.counted_stock})"
