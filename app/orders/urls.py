from __future__ import annotations

from django.urls import path

from . import views


app_name = "orders"

urlpatterns = [
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<slug:movie_slug>/", views.cart_add, name="cart_add"),
    path("cart/remove/<path:key>/", views.cart_remove, name="cart_remove"),
    path("cart/update/<path:key>/", views.cart_update, name="cart_update"),
    path("checkout/", views.checkout, name="checkout"),
    path("history/", views.order_history, name="order_history"),
    path("history/<int:pk>/", views.order_detail, name="order_detail"),
    path("return/<int:item_id>/", views.return_rental, name="return_rental"),
]
