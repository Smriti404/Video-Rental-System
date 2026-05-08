from __future__ import annotations

from django import forms


class AddToCartForm(forms.Form):
    ORDER_TYPE_CHOICES = (
        ("RENT", "Rent"),
        ("PURCHASE", "Purchase"),
    )

    order_type = forms.ChoiceField(choices=ORDER_TYPE_CHOICES)
    quantity = forms.IntegerField(min_value=1, max_value=20, initial=1)
    rental_days = forms.IntegerField(
        min_value=1,
        max_value=30,
        initial=3,
        required=False,
        help_text="Required for rentals.",
    )

    def clean(self):
        cleaned = super().clean()
        order_type = cleaned.get("order_type")
        rental_days = cleaned.get("rental_days")
        if order_type == "RENT" and not rental_days:
            self.add_error("rental_days", "Please provide rental days.")
        if order_type == "PURCHASE":
            cleaned["rental_days"] = None
        return cleaned


class CartUpdateForm(forms.Form):
    quantity = forms.IntegerField(min_value=0, max_value=20)
