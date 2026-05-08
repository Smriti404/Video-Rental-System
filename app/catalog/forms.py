from __future__ import annotations

from django import forms

from .models import Genre, Movie, StockAudit


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = (
            "title",
            "genres",
            "description",
            "rating",
            "stock",
            "rental_price",
            "purchase_price",
            "poster",
        )
        widgets = {
            "genres": forms.CheckboxSelectMultiple(),
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class GenreForm(forms.ModelForm):
    class Meta:
        model = Genre
        fields = ("name",)


class StockAuditForm(forms.ModelForm):
    class Meta:
        model = StockAudit
        fields = ("movie", "counted_stock", "note")
