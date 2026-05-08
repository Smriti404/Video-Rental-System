from __future__ import annotations

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Notification, Order


@receiver(post_save, sender=Order)
def order_status_notification(sender, instance: Order, created: bool, **kwargs):
    if created:
        return
    if instance.status == Order.Status.COMPLETED:
        if Notification.objects.filter(
            user=instance.user,
            title="Order completed",
            related_order=instance,
        ).exists():
            return
        Notification.objects.create(
            user=instance.user,
            title="Order completed",
            message=f"Your order #{instance.pk} has been completed.",
            related_order=instance,
        )
