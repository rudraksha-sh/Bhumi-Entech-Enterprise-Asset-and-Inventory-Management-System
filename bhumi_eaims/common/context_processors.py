"""Context processor exposing company / developer branding to all templates."""
from django.conf import settings


def company_branding(_request):
    return {
        "COMPANY_NAME": settings.COMPANY_NAME,
        "COMPANY_SHORT": settings.COMPANY_SHORT,
        "COMPANY_ADDRESS": settings.COMPANY_ADDRESS,
        "DEVELOPER_NAME": settings.DEVELOPER_NAME,
        "DEVELOPER_MOBILE": settings.DEVELOPER_MOBILE,
        "DEVELOPER_EMAIL": settings.DEVELOPER_EMAIL,
    }
