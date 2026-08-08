"""Core inventory models: Item, ItemImage, ItemDocument, PurchaseRecommendation."""
from __future__ import annotations

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from categories.models import Category, SubCategory
from common.choices import (
    DocumentKind, InventoryStatus, MeasurementUnit,
)
from common.constants import CRITICAL_STOCK_RATIO, LOW_STOCK_RATIO
from common.models import BaseModel
from common.utils import build_barcode_png, build_qr_png, generate_code
from suppliers.models import Supplier
from warehouse.models import Warehouse


def item_image_path(instance, filename: str) -> str:
    return f"inventory/items/{instance.item.id}/images/{filename}"


def item_doc_path(instance, filename: str) -> str:
    return f"inventory/items/{instance.item.id}/docs/{filename}"


def item_barcode_path(instance, filename: str) -> str:
    return f"inventory/items/{instance.id}/codes/{filename}"


class Item(BaseModel):
    """Master record for a stockable inventory / asset item."""

    item_code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=200, db_index=True)

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="items",
    )
    subcategory = models.ForeignKey(
        SubCategory, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="items",
    )

    description = models.TextField(blank=True)
    brand = models.CharField(max_length=120, blank=True)
    model = models.CharField(max_length=120, blank=True)
    serial_number = models.CharField(max_length=120, blank=True, db_index=True)
    part_number = models.CharField(max_length=120, blank=True, db_index=True)
    manufacturer = models.CharField(max_length=180, blank=True)

    supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="items",
    )
    warehouse = models.ForeignKey(
        Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="items",
    )
    location = models.CharField(max_length=180, blank=True)

    current_stock = models.PositiveIntegerField(default=0)
    reserved_stock = models.PositiveIntegerField(default=0)
    minimum_stock = models.PositiveIntegerField(default=0)
    maximum_stock = models.PositiveIntegerField(default=0)
    reorder_quantity = models.PositiveIntegerField(default=0)

    unit = models.CharField(
        max_length=16, choices=MeasurementUnit.choices,
        default=MeasurementUnit.NOS,
    )

    purchase_price = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    current_value = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    purchase_date = models.DateField(null=True, blank=True)
    warranty_expiry = models.DateField(null=True, blank=True)

    barcode_value = models.CharField(max_length=64, blank=True, db_index=True)
    barcode_image = models.ImageField(
        upload_to=item_barcode_path, blank=True, null=True,
    )
    qr_image = models.ImageField(
        upload_to=item_barcode_path, blank=True, null=True,
    )

    status = models.CharField(
        max_length=32, choices=InventoryStatus.choices,
        default=InventoryStatus.AVAILABLE,
    )
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Inventory Item"
        indexes = [
            models.Index(fields=["item_code"]),
            models.Index(fields=["name"]),
            models.Index(fields=["barcode_value"]),
            models.Index(fields=["serial_number"]),
        ]

    def __str__(self) -> str:
        return f"{self.item_code} · {self.name}"

    # ---------- stock helpers ----------

    @property
    def available_stock(self) -> int:
        return max(self.current_stock - self.reserved_stock, 0)

    @property
    def is_out_of_stock(self) -> bool:
        return self.available_stock <= 0

    @property
    def is_critical_stock(self) -> bool:
        return (
            self.minimum_stock > 0
            and self.available_stock <= self.minimum_stock * CRITICAL_STOCK_RATIO
        )

    @property
    def is_low_stock(self) -> bool:
        return (
            self.minimum_stock > 0
            and self.available_stock <= self.minimum_stock * LOW_STOCK_RATIO
            and not self.is_critical_stock
        )

    @property
    def stock_health(self) -> str:
        if self.is_out_of_stock:
            return "out"
        if self.is_critical_stock:
            return "critical"
        if self.is_low_stock:
            return "low"
        return "ok"

    @property
    def stock_health_label(self) -> str:
        return {
            "out": "Out of Stock",
            "critical": "Critical",
            "low": "Low",
            "ok": "Healthy",
        }[self.stock_health]

    @property
    def reorder_suggested(self) -> bool:
        return self.is_critical_stock or self.is_out_of_stock

    @property
    def is_below_reorder_threshold(self) -> bool:
        return self.reorder_quantity > 0 and 0 < self.available_stock <= self.reorder_quantity

    # ---------- persistence ----------

    def save(self, *args, **kwargs):
        creating = self._state.adding
        if not self.item_code:
            self.item_code = generate_code("INV", 8)
        if not self.barcode_value:
            self.barcode_value = self.item_code.replace("-", "")
        super().save(*args, **kwargs)

        regen = creating or not self.qr_image or not self.barcode_image
        if regen:
            self.qr_image.save(
                f"qr_{self.item_code}.png",
                build_qr_png(self.item_code),
                save=False,
            )
            try:
                self.barcode_image.save(
                    f"bc_{self.item_code}.png",
                    build_barcode_png(self.barcode_value),
                    save=False,
                )
            except Exception:
                # barcode gen may fail on very short strings - non fatal.
                pass
            super().save(update_fields=["qr_image", "barcode_image"])


class ItemImage(BaseModel):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to=item_image_path)
    caption = models.CharField(max_length=180, blank=True)
    is_primary = models.BooleanField(default=False)

    class Meta:
        ordering = ("-is_primary", "-created_at")

    def __str__(self) -> str:
        return f"Image for {self.item.item_code}"


class ItemDocument(BaseModel):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="documents")
    kind = models.CharField(max_length=32, choices=DocumentKind.choices)
    title = models.CharField(max_length=180)
    file = models.FileField(upload_to=item_doc_path)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ("kind", "title")

    def __str__(self) -> str:
        return f"{self.get_kind_display()} - {self.title}"


class PurchaseRecommendation(BaseModel):
    """Engineer suggestion when an item they need isn't in stock."""

    requester = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True,
        related_name="purchase_recommendations",
    )
    product_name = models.CharField(max_length=200)
    supplier_name = models.CharField(max_length=180, blank=True)
    estimated_price = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00"),
    )
    quantity = models.PositiveIntegerField(default=1)
    purchase_link = models.URLField(blank=True)
    reason = models.TextField(blank=True)
    reviewed = models.BooleanField(default=False)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return self.product_name
