from __future__ import annotations

from django.urls import path

from . import views


app_name = "dashboard"

urlpatterns = [
    path("", views.dashboard_home, name="home"),
    path("movies/", views.movies_list, name="movies_list"),
    path("movies/add/", views.movie_add, name="movie_add"),
    path("movies/<int:pk>/edit/", views.movie_edit, name="movie_edit"),
    path("movies/<int:pk>/delete/", views.movie_delete, name="movie_delete"),
    path("genres/", views.genres_list, name="genres_list"),
    path("orders/", views.orders_list, name="orders_list"),
    path("orders/<int:pk>/", views.orders_detail, name="orders_detail"),
    path("users/", views.users_list, name="users_list"),
    path("stock/audit/", views.stock_audit, name="stock_audit"),
]
