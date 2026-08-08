"""Utility helpers used across modules."""
from __future__ import annotations

import io
import secrets

import qrcode
from barcode import Code128
from barcode.writer import ImageWriter
from django.core.files.base import ContentFile


def generate_code(prefix: str, length: int = 8) -> str:
    """Generate a short URL-safe upper-case code, e.g. 'INV-9F3ABX21'."""
    token = secrets.token_hex(length // 2).upper()
    return f"{prefix.upper()}-{token[:length]}"


def build_qr_png(payload: str) -> ContentFile:
    """Return a Django ContentFile holding a QR code PNG for ``payload``."""
    qr = qrcode.QRCode(box_size=6, border=2)
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"qr_{payload}.png")


def build_barcode_png(payload: str) -> ContentFile:
    """Return a Django ContentFile holding a Code128 barcode PNG."""
    buffer = io.BytesIO()
    Code128(payload, writer=ImageWriter()).write(buffer)
    return ContentFile(buffer.getvalue(), name=f"bc_{payload}.png")


def client_ip(request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "") or ""


def user_agent(request) -> str:
    return request.META.get("HTTP_USER_AGENT", "")[:512]
