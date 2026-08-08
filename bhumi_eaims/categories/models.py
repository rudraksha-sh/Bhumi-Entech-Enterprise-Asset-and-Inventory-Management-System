from django.db import models

from common.choices import ActiveStatus
from common.models import BaseModel


class Category(BaseModel):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=16, choices=ActiveStatus.choices, default=ActiveStatus.ACTIVE,
    )

    class Meta:
        ordering = ("name",)
        verbose_name_plural = "Categories"

    def __str__(self) -> str:
        return self.name


class SubCategory(BaseModel):
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="subcategories",
    )
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=16, choices=ActiveStatus.choices, default=ActiveStatus.ACTIVE,
    )

    class Meta:
        ordering = ("category__name", "name")
        unique_together = (("category", "name"),)
        verbose_name_plural = "Subcategories"

    def __str__(self) -> str:
        return f"{self.category.name} › {self.name}"
