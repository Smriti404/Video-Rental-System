from django.apps import AppConfig


class OrdersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "app.orders"

    def ready(self) -> None:  # pragma: no cover
        from . import signals  # noqa: F401
