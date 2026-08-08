from django.conf import settings
from django.db import models

from common.choices import NotificationCategory
from common.models import BaseModel


class Notification(BaseModel):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="notifications",
    )
    category = models.CharField(
        max_length=32, choices=NotificationCategory.choices,
        default=NotificationCategory.SYSTEM,
    )
    title = models.CharField(max_length=180)
    body = models.TextField(blank=True)
    url = models.CharField(max_length=255, blank=True)
    read = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [models.Index(fields=["recipient", "read"])]

    def __str__(self) -> str:
        return f"→ {self.recipient} · {self.title}"

    def icon(self) -> str:
        return {
            NotificationCategory.REQUEST_NEW: "bi-inbox",
            NotificationCategory.REQUEST_APPROVED: "bi-check2-circle",
            NotificationCategory.REQUEST_REJECTED: "bi-x-octagon",
            NotificationCategory.LOW_STOCK: "bi-exclamation-triangle",
            NotificationCategory.CRITICAL_STOCK: "bi-exclamation-octagon",
            NotificationCategory.RETURN_DUE: "bi-clock-history",
            NotificationCategory.SYSTEM: "bi-info-circle",
        }.get(self.category, "bi-bell")
