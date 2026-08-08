from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class BhumiUserAdmin(UserAdmin):
    list_display = ("employee_id", "username", "email", "full_name", "role",
                    "department", "is_active")
    list_filter = ("role", "is_active", "department", "status")
    search_fields = ("employee_id", "username", "email", "first_name", "last_name")
    ordering = ("first_name",)
    fieldsets = UserAdmin.fieldsets + (
        ("BHUMI EAIMS Profile", {
            "fields": ("employee_id", "phone_number", "profile_picture",
                       "department", "designation", "role", "status",
                       "password_changed_at"),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("BHUMI EAIMS Profile", {
            "fields": ("employee_id", "email", "phone_number",
                       "department", "designation", "role", "status"),
        }),
    )
