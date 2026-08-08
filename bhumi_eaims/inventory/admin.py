from django.contrib import admin

from .models import Item, ItemDocument, ItemImage, PurchaseRecommendation


class ItemImageInline(admin.TabularInline):
    model = ItemImage
    extra = 0


class ItemDocumentInline(admin.TabularInline):
    model = ItemDocument
    extra = 0


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("item_code", "name", "category", "current_stock",
                    "minimum_stock", "status", "is_active")
    list_filter = ("category", "status", "is_active")
    search_fields = ("item_code", "name", "serial_number",
                     "part_number", "barcode_value")
    inlines = [ItemImageInline, ItemDocumentInline]
    readonly_fields = ("qr_image", "barcode_image", "created_at", "updated_at")


@admin.register(PurchaseRecommendation)
class PurchaseRecommendationAdmin(admin.ModelAdmin):
    list_display = ("product_name", "requester", "quantity",
                    "estimated_price", "reviewed", "created_at")
    list_filter = ("reviewed",)
    search_fields = ("product_name", "supplier_name")
