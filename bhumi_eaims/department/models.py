from django.conf import settings
from django.db import models

from common.choices import ActiveStatus
from common.models import BaseModel


class Department(BaseModel):
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="managed_departments",
    )
    status = models.CharField(
        max_length=16, choices=ActiveStatus.choices, default=ActiveStatus.ACTIVE,
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Department"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"
