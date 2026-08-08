"""Reusable abstract models: UUID PK, timestamps, soft-delete flag."""
from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models


class TimeStampedMixin(models.Model):
    """Track row creation and last-modification timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class UUIDPrimaryKeyMixin(models.Model):
    """Use UUID (v4) as the primary key."""

    id = models.UUIDField(  # noqa: A003
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    class Meta:
        abstract = True


class ActorTrackedMixin(models.Model):
    """Track user who created / last updated a record."""

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="%(class)s_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="%(class)s_updated",
    )

    class Meta:
        abstract = True


class SoftDeleteMixin(models.Model):
    """Allow soft-delete via `is_active` toggle (never hard-delete audit-critical rows)."""

    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        abstract = True


class BaseModel(UUIDPrimaryKeyMixin, TimeStampedMixin, ActorTrackedMixin, SoftDeleteMixin):
    """Default abstract for every enterprise entity in BHUMI EAIMS."""

    class Meta:
        abstract = True
        ordering = ("-created_at",)
