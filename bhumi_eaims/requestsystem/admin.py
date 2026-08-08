from django.contrib import admin
from .models import InventoryRequest


@admin.register(InventoryRequest)
class InventoryRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "item", "requester", "quantity",
                    "status", "priority", "created_at")
    list_filter = ("status", "priority", "nature")
    search_fields = ("item__name", "purpose", "requester__username")
