from django.db import models

from common.models import BaseModel


class Warehouse(BaseModel):
    name = models.CharField(max_length=120, unique=True)
    location = models.CharField(max_length=200, blank=True)
    rack = models.CharField(max_length=50, blank=True)
    shelf = models.CharField(max_length=50, blank=True)
    bin_code = models.CharField(max_length=50, blank=True, verbose_name="Bin")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ("name",)

    def __str__(self) -> str:
        segments = [self.name]
        loc = [x for x in (self.rack, self.shelf, self.bin_code) if x]
        if loc:
            segments.append("/".join(loc))
        return " · ".join(segments)
