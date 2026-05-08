from __future__ import annotations

from django.contrib import admin

from .models import Genre, Movie, StockAdjustment, StockAudit


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "stock", "rental_price", "purchase_price")
    list_filter = ("genres",)
    search_fields = ("title",)
    prepopulated_fields = {"slug": ("title",)}


@admin.register(StockAdjustment)
class StockAdjustmentAdmin(admin.ModelAdmin):
    list_display = ("movie", "delta", "reason", "adjusted_by", "created_at")
    list_filter = ("created_at",)
    search_fields = ("movie__title", "reason")


@admin.register(StockAudit)
class StockAuditAdmin(admin.ModelAdmin):
    list_display = ("movie", "counted_stock", "audited_by", "created_at")
    list_filter = ("created_at",)
    search_fields = ("movie__title", "note")
