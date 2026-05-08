from __future__ import annotations

from django.core.management.base import BaseCommand
from django.utils import timezone

from app.orders.models import Notification, OrderItem


class Command(BaseCommand):
    help = "Send in-app notifications for overdue rentals."

    def handle(self, *args, **options):
        now = timezone.now()
        overdue = (
            OrderItem.objects.select_related("order", "movie", "order__user")
            .filter(order_type=OrderItem.Type.RENT, due_date__lt=now, returned_at__isnull=True)
            .order_by("due_date")
        )

        created = 0
        for item in overdue:
            Notification.objects.create(
                user=item.order.user,
                title="Rental overdue",
                message=f"Your rental for '{item.movie.title}' is overdue. Please return it.",
                related_order=item.order,
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(f"Created {created} overdue notifications."))
