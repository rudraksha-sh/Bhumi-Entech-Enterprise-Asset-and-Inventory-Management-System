"""Utility to create typed notifications for common events."""
from django.contrib.auth import get_user_model
from django.urls import reverse

from common.choices import NotificationCategory, UserRole

from .models import Notification


def _notify_managers(**kwargs) -> None:
    User = get_user_model()
    recipients = User.objects.filter(
        role__in=[UserRole.STORE_MANAGER, UserRole.SUPER_ADMIN], is_active=True,
    )
    for user in recipients:
        Notification.objects.create(recipient=user, **kwargs)


class _NotificationBus:
    def new_request(self, req) -> None:
        _notify_managers(
            category=NotificationCategory.REQUEST_NEW,
            title=f"New request from {req.requester.full_name}",
            body=f"{req.quantity} × {req.item.name} — {req.get_priority_display()}",
            url=reverse("requestsystem:detail", args=[req.id]),
        )

    def request_approved(self, req) -> None:
        Notification.objects.create(
            recipient=req.requester,
            category=NotificationCategory.REQUEST_APPROVED,
            title=f"Request approved · {req.item.name}",
            body=f"Approved by {req.reviewed_by.full_name if req.reviewed_by else 'store manager'}",
            url=reverse("requestsystem:detail", args=[req.id]),
        )

    def request_rejected(self, req) -> None:
        Notification.objects.create(
            recipient=req.requester,
            category=NotificationCategory.REQUEST_REJECTED,
            title=f"Request rejected · {req.item.name}",
            body=req.rejection_reason,
            url=reverse("requestsystem:detail", args=[req.id]),
        )

    def low_stock(self, item) -> None:
        _notify_managers(
            category=NotificationCategory.LOW_STOCK,
            title=f"Low stock: {item.name}",
            body=f"Available {item.available_stock} of min {item.minimum_stock}",
            url=reverse("inventory:detail", args=[item.id]),
        )

    def critical_stock(self, item) -> None:
        _notify_managers(
            category=NotificationCategory.CRITICAL_STOCK,
            title=f"Critical stock: {item.name}",
            body=f"Available {item.available_stock} of min {item.minimum_stock}",
            url=reverse("inventory:detail", args=[item.id]),
        )


notify = _NotificationBus()
