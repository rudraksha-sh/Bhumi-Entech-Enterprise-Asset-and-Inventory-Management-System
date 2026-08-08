from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from categories.models import Category
from common.choices import RequestStatus, UserRole
from department.models import Department
from inventory.models import Item
from requestsystem.models import InventoryRequest
from suppliers.models import Supplier
from warehouse.models import Warehouse


class DashboardKpiTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Maintenance", code="MNT")
        self.manager = User.objects.create_user(
            username="store-manager",
            email="store-manager@example.com",
            password="secret123",
            employee_id="EMP-MGR-001",
            role=UserRole.STORE_MANAGER,
        )
        self.client_user = User.objects.create_user(
            username="client-user",
            email="client@example.com",
            password="secret123",
            employee_id="EMP-CLI-001",
            role=UserRole.ENGINEER,
            department=self.department,
        )

        category = Category.objects.create(name="Electrical")
        supplier = Supplier.objects.create(name="Test Supplier")
        warehouse = Warehouse.objects.create(name="Main Warehouse")

        self.low_stock_item = Item.objects.create(
            item_code="INV-LOW-001",
            name="Low Threshold Item",
            category=category,
            supplier=supplier,
            warehouse=warehouse,
            current_stock=6,
            minimum_stock=2,
            maximum_stock=20,
            reorder_quantity=5,
        )
        self.ok_item = Item.objects.create(
            item_code="INV-OK-001",
            name="Healthy Item",
            category=category,
            supplier=supplier,
            warehouse=warehouse,
            current_stock=12,
            minimum_stock=2,
            maximum_stock=20,
            reorder_quantity=5,
        )

    def test_dashboard_shows_client_name_and_reorder_threshold_low_kpi(self):
        request = InventoryRequest.objects.create(
            item=self.low_stock_item,
            requester=self.client_user,
            quantity=2,
            purpose="Routine maintenance",
            status=RequestStatus.APPROVED,
        )

        self.client.force_login(self.manager)
        self.client.get(reverse("requestsystem:issue", args=[request.id]))
        response = self.client.get(reverse("dashboard:index"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["kpi"]["low"], 1)
        recent_txn = response.context["recent_txn"]
        self.assertGreaterEqual(len(recent_txn), 1)
        self.assertEqual(recent_txn[0].display_user_name, self.client_user.full_name)
