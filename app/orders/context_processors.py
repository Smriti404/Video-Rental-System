from __future__ import annotations

from .cart import Cart
from .models import Notification


def cart(request):
    return {"cart": Cart(request)}


def unread_notifications_count(request):
    if not getattr(request, "user", None) or not request.user.is_authenticated:
        return {"unread_notifications_count": 0}
    count = Notification.objects.filter(user=request.user, is_read=False).count()
    return {"unread_notifications_count": count}
