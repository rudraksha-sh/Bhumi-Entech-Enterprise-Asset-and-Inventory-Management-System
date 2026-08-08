from django.conf import settings
from django.db import models

from common.choices import TransactionType
from common.models import BaseModel


class StockTransaction(BaseModel):
    """Immutable log of every stock movement."""

    item = models.ForeignKey(
        "inventory.Item", on_delete=models.PROTECT, related_name="transactions",
    )
    txn_type = models.CharField(max_length=32, choices=TransactionType.choices)
    quantity = models.IntegerField()
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="stock_transactions",
    )
    department = models.ForeignKey(
        "department.Department", on_delete=models.SET_NULL, null=True, blank=True,
    )
    date = models.DateTimeField(auto_now_add=True)
    reason = models.TextField(blank=True)
    previous_stock = models.IntegerField(default=0)
    new_stock = models.IntegerField(default=0)
    reference = models.CharField(max_length=64, blank=True,
                                 help_text="e.g. request id / PO number")

    class Meta:
        ordering = ("-date",)
        indexes = [
            models.Index(fields=["-date"]),
            models.Index(fields=["txn_type"]),
        ]

    def __str__(self) -> str:
        return f"{self.get_txn_type_display()} · {self.item.item_code} · {self.quantity}"
