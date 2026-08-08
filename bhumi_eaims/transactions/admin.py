from django.contrib import admin
from .models import StockTransaction


@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ("date", "item", "txn_type", "quantity",
                    "previous_stock", "new_stock", "user")
    list_filter = ("txn_type", "department")
    search_fields = ("item__name", "item__item_code", "reference")
    readonly_fields = [f.name for f in StockTransaction._meta.fields]
