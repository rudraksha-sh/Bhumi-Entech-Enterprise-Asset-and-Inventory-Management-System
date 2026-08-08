"""Enumerations & choice-fields shared across apps."""
from django.db import models


class UserRole(models.TextChoices):
    SUPER_ADMIN = "SUPER_ADMIN", "Super Admin"
    STORE_MANAGER = "STORE_MANAGER", "Store Manager"
    ENGINEER = "ENGINEER", "Engineer"
    MANAGEMENT = "MANAGEMENT", "Management"


class ActiveStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    INACTIVE = "INACTIVE", "Inactive"


class InventoryStatus(models.TextChoices):
    AVAILABLE = "AVAILABLE", "Available"
    RESERVED = "RESERVED", "Reserved"
    ISSUED = "ISSUED", "Issued"
    DAMAGED = "DAMAGED", "Damaged"
    LOST = "LOST", "Lost"
    DISPOSED = "DISPOSED", "Disposed"
    UNDER_MAINTENANCE = "UNDER_MAINTENANCE", "Under Maintenance"


class TransactionType(models.TextChoices):
    RECEIVED = "RECEIVED", "Goods Received"
    ISSUE = "ISSUE", "Issue"
    RETURN = "RETURN", "Return"
    TRANSFER = "TRANSFER", "Transfer"
    ADJUSTMENT = "ADJUSTMENT", "Adjustment"
    DAMAGE = "DAMAGE", "Damage"
    LOST = "LOST", "Lost"
    DISPOSED = "DISPOSED", "Disposed"
    SCRAP = "SCRAP", "Scrap"


class RequestStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    APPROVED = "APPROVED", "Approved"
    REJECTED = "REJECTED", "Rejected"
    ISSUED = "ISSUED", "Issued"
    RETURNED = "RETURNED", "Returned"
    CANCELLED = "CANCELLED", "Cancelled"


class RequestPriority(models.TextChoices):
    LOW = "LOW", "Low"
    NORMAL = "NORMAL", "Normal"
    HIGH = "HIGH", "High"
    CRITICAL = "CRITICAL", "Critical"


class RequestNature(models.TextChoices):
    RETURNABLE = "RETURNABLE", "Returnable"
    PERMANENT = "PERMANENT", "Permanent"


class DocumentKind(models.TextChoices):
    INVOICE = "INVOICE", "Invoice"
    DATASHEET = "DATASHEET", "Datasheet"
    MANUAL = "MANUAL", "Manual"
    WARRANTY = "WARRANTY", "Warranty"
    PURCHASE_ORDER = "PURCHASE_ORDER", "Purchase Order"
    OTHER = "OTHER", "Other"


class NotificationCategory(models.TextChoices):
    REQUEST_NEW = "REQUEST_NEW", "New Request"
    REQUEST_APPROVED = "REQUEST_APPROVED", "Request Approved"
    REQUEST_REJECTED = "REQUEST_REJECTED", "Request Rejected"
    LOW_STOCK = "LOW_STOCK", "Low Stock"
    CRITICAL_STOCK = "CRITICAL_STOCK", "Critical Stock"
    RETURN_DUE = "RETURN_DUE", "Return Due"
    SYSTEM = "SYSTEM", "System"


class MeasurementUnit(models.TextChoices):
    NOS = "NOS", "Nos (Number)"
    PCS = "PCS", "Pieces"
    KG = "KG", "Kilogram"
    GRAM = "GRAM", "Gram"
    LITER = "LITER", "Liter"
    METER = "METER", "Meter"
    BOX = "BOX", "Box"
    PACK = "PACK", "Pack"
    ROLL = "ROLL", "Roll"
    SET = "SET", "Set"
