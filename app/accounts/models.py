from __future__ import annotations

from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Small user profile extension."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=30, blank=True)

    def __str__(self) -> str:
        return f"Profile({self.user.username})"
