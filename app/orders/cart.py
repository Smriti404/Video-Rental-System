from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

from app.catalog.models import Movie


SESSION_KEY = "cart"


@dataclass(frozen=True)
class CartLine:
    key: str
    movie: Movie
    quantity: int
    order_type: str
    rental_days: int | None
    unit_price: Decimal

    @property
    def line_total(self) -> Decimal:
        return self.unit_price * self.quantity


class Cart:
    """Session-backed cart."""

    def __init__(self, request):
        self.session = request.session
        self._cart = self.session.get(SESSION_KEY, {})

    def save(self) -> None:
        self.session[SESSION_KEY] = self._cart
        self.session.modified = True

    def clear(self) -> None:
        self._cart = {}
        self.save()

    def _make_key(self, movie_id: int, order_type: str, rental_days: int | None) -> str:
        rental_days_part = str(rental_days or "")
        return f"{movie_id}:{order_type}:{rental_days_part}"

    def add(self, *, movie: Movie, quantity: int, order_type: str, rental_days: int | None = None) -> None:
        key = self._make_key(movie.id, order_type, rental_days)
        if key not in self._cart:
            self._cart[key] = {
                "movie_id": movie.id,
                "quantity": 0,
                "order_type": order_type,
                "rental_days": rental_days,
            }
        self._cart[key]["quantity"] += int(quantity)
        self.save()

    def set_quantity(self, *, key: str, quantity: int) -> None:
        if key not in self._cart:
            return
        quantity = int(quantity)
        if quantity <= 0:
            del self._cart[key]
        else:
            self._cart[key]["quantity"] = quantity
        self.save()

    def remove(self, *, key: str) -> None:
        if key in self._cart:
            del self._cart[key]
            self.save()

    def __len__(self) -> int:
        return sum(int(item["quantity"]) for item in self._cart.values())

    def lines(self) -> Iterable[CartLine]:
        movie_ids = [item["movie_id"] for item in self._cart.values()]
        movies_by_id = {m.id: m for m in Movie.objects.filter(id__in=movie_ids)}
        for key, item in self._cart.items():
            movie = movies_by_id.get(item["movie_id"])
            if not movie:
                continue
            order_type = item["order_type"]
            rental_days = item.get("rental_days")
            unit_price = movie.rental_price if order_type == "RENT" else movie.purchase_price
            yield CartLine(
                key=key,
                movie=movie,
                quantity=int(item["quantity"]),
                order_type=order_type,
                rental_days=int(rental_days) if rental_days else None,
                unit_price=unit_price,
            )

    @property
    def subtotal(self) -> Decimal:
        total = Decimal("0.00")
        for line in self.lines():
            total += line.line_total
        return total
