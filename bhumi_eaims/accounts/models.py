"""Custom user model for BHUMI EAIMS."""
from __future__ import annotations

import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

from common.choices import ActiveStatus, UserRole
from common.validators import phone_validator

from .managers import UserManager


def profile_upload_to(instance, filename: str) -> str:
    return f"profiles/{instance.id}/{filename}"


class User(AbstractUser):
    """Enterprise user with role-based access control and profile fields."""

    id = models.UUIDField(  # noqa: A003
        primary_key=True, default=uuid.uuid4, editable=False,
    )
    employee_id = models.CharField(max_length=32, unique=True)
    phone_number = models.CharField(
        max_length=20, blank=True, validators=[phone_validator],
    )
    profile_picture = models.ImageField(
        upload_to=profile_upload_to, blank=True, null=True,
    )
    department = models.ForeignKey(
        "department.Department",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="users",
    )
    designation = models.CharField(max_length=120, blank=True)
    role = models.CharField(
        max_length=32, choices=UserRole.choices, default=UserRole.ENGINEER,
    )
    status = models.CharField(
        max_length=16, choices=ActiveStatus.choices, default=ActiveStatus.ACTIVE,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    password_changed_at = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    REQUIRED_FIELDS = ["email", "employee_id"]

    class Meta:
        ordering = ("first_name", "last_name")
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self) -> str:
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    # -------- helpers --------

    @property
    def full_name(self) -> str:
        return (self.get_full_name() or self.username).strip()

    @property
    def is_super_admin(self) -> bool:
        return self.is_superuser or self.role == UserRole.SUPER_ADMIN

    @property
    def is_store_manager(self) -> bool:
        return self.role == UserRole.STORE_MANAGER

    @property
    def is_engineer(self) -> bool:
        return self.role == UserRole.ENGINEER

    @property
    def is_management(self) -> bool:
        return self.role == UserRole.MANAGEMENT

    def role_badge_class(self) -> str:
        mapping = {
            UserRole.SUPER_ADMIN: "role-badge role-badge--admin",
            UserRole.STORE_MANAGER: "role-badge role-badge--manager",
            UserRole.ENGINEER: "role-badge role-badge--engineer",
            UserRole.MANAGEMENT: "role-badge role-badge--management",
        }
        return mapping.get(self.role, "role-badge")
