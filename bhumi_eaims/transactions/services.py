"""Service functions to record stock movements atomically."""
from __future__ import annotations

from django.db import transaction

from common.choices import TransactionType
from inventory.models import Item

from .models import StockTransaction


DECREASING = {
    TransactionType.ISSUE, TransactionType.DAMAGE, TransactionType.LOST,
    TransactionType.DISPOSED, TransactionType.SCRAP,
}
INCREASING = {TransactionType.RECEIVED, TransactionType.RETURN}


@transaction.atomic
def record_movement(*, item: Item, txn_type: str, quantity: int, user,
                    department=None, reason: str = "",
                    reference: str = "") -> StockTransaction:
    """Update ``item.current_stock`` and append a transaction row."""
    item = Item.objects.select_for_update().get(pk=item.pk)
    previous = item.current_stock

    if txn_type in DECREASING:
        item.current_stock = max(previous - quantity, 0)
    elif txn_type in INCREASING:
        item.current_stock = previous + quantity
    elif txn_type == TransactionType.ADJUSTMENT:
        item.current_stock = max(quantity, 0)
    elif txn_type == TransactionType.TRANSFER:
        # Stock unchanged; movement is location-only.
        pass

    item.updated_by = user
    item.save(update_fields=["current_stock", "updated_by", "updated_at"])

    return StockTransaction.objects.create(
        item=item,
        txn_type=txn_type,
        quantity=quantity,
        user=user,
        department=department,
        reason=reason,
        previous_stock=previous,
        new_stock=item.current_stock,
        reference=reference,
        created_by=user,
        updated_by=user,
    )
