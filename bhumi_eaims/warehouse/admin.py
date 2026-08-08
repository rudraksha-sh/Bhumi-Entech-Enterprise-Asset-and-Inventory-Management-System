from django.contrib import admin
from .models import Warehouse


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "rack", "shelf", "bin_code", "is_active")
    search_fields = ("name", "location")
