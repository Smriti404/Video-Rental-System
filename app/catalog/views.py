from __future__ import annotations

from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render

from .models import Genre, Movie


def movie_list(request: HttpRequest) -> HttpResponse:
    q = (request.GET.get("q") or "").strip()
    genre_slug = (request.GET.get("genre") or "").strip()

    movies = Movie.objects.all().prefetch_related("genres")
    if q:
        movies = movies.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if genre_slug:
        movies = movies.filter(genres__slug=genre_slug)

    genres = Genre.objects.all()
    return render(
        request,
        "catalog/movie_list.html",
        {"movies": movies, "genres": genres, "q": q, "genre_slug": genre_slug},
    )


def movie_detail(request: HttpRequest, slug: str) -> HttpResponse:
    movie = get_object_or_404(Movie.objects.prefetch_related("genres"), slug=slug)
    return render(request, "catalog/movie_detail.html", {"movie": movie})
