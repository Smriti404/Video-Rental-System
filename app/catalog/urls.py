from __future__ import annotations

from django.urls import path

from . import views


app_name = "catalog"

urlpatterns = [
    path("", views.movie_list, name="movie_list"),
    path("movies/<slug:slug>/", views.movie_detail, name="movie_detail"),
]
