from django.conf import settings
from django.db import models

from common.choices import RequestNature, RequestPriority, RequestStatus
from common.models import BaseModel


class InventoryRequest(BaseModel):
    """Engineer's request for one or more units of a stocked item."""

    item = models.ForeignKey(
        "inventory.Item", on_delete=models.PROTECT, related_name="requests",
    )
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name="inventory_requests",
    )
    quantity = models.PositiveIntegerField()
    purpose = models.TextField()
    priority = models.CharField(
        max_length=16, choices=RequestPriority.choices,
        default=RequestPriority.NORMAL,
    )
    current_location = models.CharField(max_length=180, blank=True)
    nature = models.CharField(
        max_length=16, choices=RequestNature.choices,
        default=RequestNature.RETURNABLE,
    )
    expected_return_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(blank=True)

    status = models.CharField(
        max_length=16, choices=RequestStatus.choices,
        default=RequestStatus.PENDING,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="reviewed_requests",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    issue_date = models.DateTimeField(null=True, blank=True)
    actual_return_date = models.DateTimeField(null=True, blank=True)
    return_condition = models.CharField(max_length=180, blank=True)
    damage_report = models.TextField(blank=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self) -> str:
        return f"Request #{str(self.id)[:8]} · {self.item.name} · {self.get_status_display()}"

    @property
    def is_late(self) -> bool:
        if self.status != RequestStatus.ISSUED or not self.expected_return_date:
            return False
        from django.utils import timezone
        return timezone.now().date() > self.expected_return_date

    def priority_class(self) -> str:
        return {
            RequestPriority.LOW: "badge bg-secondary",
            RequestPriority.NORMAL: "badge bg-info text-dark",
            RequestPriority.HIGH: "badge bg-warning text-dark",
            RequestPriority.CRITICAL: "badge bg-danger",
        }.get(self.priority, "badge bg-secondary")

    def status_class(self) -> str:
        return {
            RequestStatus.PENDING: "badge bg-warning text-dark",
            RequestStatus.APPROVED: "badge bg-success",
            RequestStatus.REJECTED: "badge bg-danger",
            RequestStatus.ISSUED: "badge bg-primary",
            RequestStatus.RETURNED: "badge bg-secondary",
            RequestStatus.CANCELLED: "badge bg-dark",
        }.get(self.status, "badge bg-secondary")
