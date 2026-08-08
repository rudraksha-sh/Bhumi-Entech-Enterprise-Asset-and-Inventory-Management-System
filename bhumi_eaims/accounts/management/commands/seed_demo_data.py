"""Seed demo data - demo users for all four roles, sample categories, warehouses, suppliers, items."""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from categories.models import Category, SubCategory
from common.choices import (
    ActiveStatus, InventoryStatus, MeasurementUnit, UserRole,
)
from department.models import Department
from inventory.models import Item
from suppliers.models import Supplier
from warehouse.models import Warehouse


DEMO_USERS = [
    ("admin", "admin@bhumi.local", "Admin123!@#", "BHM-001",
     "Super", "Admin", UserRole.SUPER_ADMIN, True),
    ("store_manager", "manager@bhumi.local", "Manager123!@#", "BHM-002",
     "Store", "Manager", UserRole.STORE_MANAGER, False),
    ("engineer", "engineer@bhumi.local", "Engineer123!@#", "BHM-003",
     "Field", "Engineer", UserRole.ENGINEER, False),
    ("management", "management@bhumi.local", "Manage123!@#", "BHM-004",
     "Board", "Member", UserRole.MANAGEMENT, False),
]


class Command(BaseCommand):
    help = "Seed initial data for BHUMI EAIMS (idempotent)."

    @transaction.atomic
    def handle(self, *args, **options):
        self._create_users()
        self._create_departments()
        self._create_warehouses()
        self._create_categories()
        self._create_suppliers()
        self._create_items()
        self.stdout.write(self.style.SUCCESS(
            "BHUMI EAIMS seed data ready. Demo credentials:\n"
            + "\n".join(f"  {u}  /  {p}" for u, _, p, *_ in DEMO_USERS),
        ))

    def _create_users(self):
        for username, email, pwd, emp, first, last, role, is_super in DEMO_USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": email, "employee_id": emp,
                    "first_name": first, "last_name": last,
                    "role": role, "is_staff": is_super, "is_superuser": is_super,
                    "designation": role.replace("_", " ").title(),
                    "status": ActiveStatus.ACTIVE,
                },
            )
            if created:
                user.set_password(pwd)
                user.save()
                self.stdout.write(f"  + user {username}")

    def _create_departments(self):
        data = [
            ("Production", "PROD"),
            ("Maintenance", "MAINT"),
            ("Quality", "QC"),
            ("R&D", "RND"),
            ("Administration", "ADMIN"),
        ]
        for name, code in data:
            Department.objects.get_or_create(
                code=code, defaults={"name": name, "status": ActiveStatus.ACTIVE},
            )

    def _create_warehouses(self):
        data = [
            ("Main Store", "Ground Floor · Block A", "R1", "S1", "B1"),
            ("Electrical Bay", "Ground Floor · Block B", "R3", "S2", "B4"),
            ("Mechanical Bay", "First Floor · Block A", "R5", "S1", "B2"),
        ]
        for name, loc, rack, shelf, binc in data:
            Warehouse.objects.get_or_create(
                name=name,
                defaults={"location": loc, "rack": rack,
                          "shelf": shelf, "bin_code": binc},
            )

    def _create_categories(self):
        seed = {
            "Electrical": ["Cables", "Motors", "Switches", "Sensors"],
            "Mechanical": ["Bearings", "Fasteners", "Gears", "Belts"],
            "Consumables": ["Lubricants", "Gloves", "Filters"],
            "IT & Electronics": ["Laptops", "Printers", "Peripherals"],
        }
        for cat_name, subs in seed.items():
            cat, _ = Category.objects.get_or_create(name=cat_name)
            for s in subs:
                SubCategory.objects.get_or_create(category=cat, name=s)

    def _create_suppliers(self):
        data = [
            ("Siemens India Pvt. Ltd.", "Rajiv Menon", "+919812345001"),
            ("SKF Bearings India", "Priya Rao", "+919812345002"),
            ("Havells Electricals", "Anil Kumar", "+919812345003"),
            ("Dell Technologies", "Suresh Iyer", "+919812345004"),
        ]
        for name, contact, phone in data:
            Supplier.objects.get_or_create(
                name=name,
                defaults={"contact_person": contact, "phone": phone,
                          "email": name.split()[0].lower() + "@example.com"},
            )

    def _create_items(self):
        if Item.objects.exists():
            return
        wh_main = Warehouse.objects.filter(name="Main Store").first()
        wh_el = Warehouse.objects.filter(name="Electrical Bay").first()
        wh_mech = Warehouse.objects.filter(name="Mechanical Bay").first()
        supplier_map = {s.name: s for s in Supplier.objects.all()}
        cat_map = {c.name: c for c in Category.objects.all()}

        seed_items = [
            dict(name="3-phase Induction Motor 5 HP",
                 category=cat_map["Electrical"], warehouse=wh_el,
                 supplier=supplier_map["Siemens India Pvt. Ltd."],
                 brand="Siemens", model="1LE1", current_stock=12,
                 minimum_stock=5, maximum_stock=25, reorder_quantity=10,
                 purchase_price=Decimal("32000"), current_value=Decimal("28000")),
            dict(name="Deep Groove Ball Bearing 6205",
                 category=cat_map["Mechanical"], warehouse=wh_mech,
                 supplier=supplier_map["SKF Bearings India"], brand="SKF",
                 model="6205-2RS", current_stock=48, minimum_stock=20,
                 maximum_stock=100, reorder_quantity=30,
                 purchase_price=Decimal("450"), current_value=Decimal("400")),
            dict(name="MCB 32A Single Pole", category=cat_map["Electrical"],
                 warehouse=wh_el, supplier=supplier_map["Havells Electricals"],
                 brand="Havells", model="DHMGCSPF032",
                 current_stock=8, minimum_stock=15, maximum_stock=50,
                 reorder_quantity=25,
                 purchase_price=Decimal("240"), current_value=Decimal("220")),
            dict(name="Lubricating Grease 500g", category=cat_map["Consumables"],
                 warehouse=wh_main, supplier=supplier_map["SKF Bearings India"],
                 brand="SKF", model="LGMT2",
                 current_stock=2, minimum_stock=10, maximum_stock=40,
                 reorder_quantity=20, unit=MeasurementUnit.PCS,
                 purchase_price=Decimal("480"), current_value=Decimal("450")),
            dict(name="Dell Latitude 5540 Laptop",
                 category=cat_map["IT & Electronics"], warehouse=wh_main,
                 supplier=supplier_map["Dell Technologies"],
                 brand="Dell", model="Latitude 5540",
                 current_stock=6, minimum_stock=2, maximum_stock=10,
                 reorder_quantity=3,
                 purchase_price=Decimal("78000"),
                 current_value=Decimal("72000")),
            dict(name="Safety Gloves - Nitrile", category=cat_map["Consumables"],
                 warehouse=wh_main, supplier=supplier_map["Havells Electricals"],
                 brand="ANSELL", model="TouchNTuff-92-600",
                 current_stock=0, minimum_stock=50, maximum_stock=300,
                 reorder_quantity=200, unit=MeasurementUnit.BOX,
                 purchase_price=Decimal("380"), current_value=Decimal("350")),
        ]
        for data in seed_items:
            data.setdefault("status", InventoryStatus.AVAILABLE)
            Item.objects.create(**data)
