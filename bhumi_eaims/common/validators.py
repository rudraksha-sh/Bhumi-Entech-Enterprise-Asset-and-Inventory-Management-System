"""Reusable validators."""
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r"^\+?\d{7,15}$",
    message="Enter a valid phone number (7-15 digits, optional leading '+').",
)

gst_validator = RegexValidator(
    regex=r"^[0-9A-Z]{15}$",
    message="GST number must be 15 characters (uppercase letters & digits).",
)


def validate_non_negative(value) -> None:
    if value is not None and value < 0:
        raise ValidationError("Value must be zero or greater.")
