from django.db import models

from common.models import BaseModel
from common.validators import gst_validator, phone_validator


class Supplier(BaseModel):
    name = models.CharField(max_length=180, unique=True)
    gst_number = models.CharField(
        max_length=15, blank=True, validators=[gst_validator],
    )
    contact_person = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=20, blank=True, validators=[phone_validator])
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ("name",)

    def __str__(self) -> str:
        return self.name
