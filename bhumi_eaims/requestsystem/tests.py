from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from categories.models import Category
from common.choices import RequestStatus, UserRole
from department.models import Department
from inventory.models import Item
from suppliers.models import Supplier
from warehouse.models import Warehouse

from .models import InventoryRequest


class RequestIssueDepartmentTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Maintenance", code="MNT")
        self.manager = User.objects.create_user(
            username="manager1",
            email="manager1@example.com",
            password="secret123",
            employee_id="EMP-MGR-001",
            role=UserRole.STORE_MANAGER,
        )
        self.requester = User.objects.create_user(
            username="engineer1",
            email="engineer1@example.com",
            password="secret123",
            employee_id="EMP-ENG-001",
            role=UserRole.ENGINEER,
            department=self.department,
        )
        category = Category.objects.create(name="Electrical")
        supplier = Supplier.objects.create(name="Test Supplier")
        warehouse = Warehouse.objects.create(name="Main Warehouse")
        self.item = Item.objects.create(
            item_code="INV-TEST-001",
            name="Cable Tester",
            category=category,
            supplier=supplier,
            warehouse=warehouse,
            current_stock=10,
            minimum_stock=1,
            maximum_stock=20,
            reorder_quantity=5,
        )
        self.request = InventoryRequest.objects.create(
            item=self.item,
            requester=self.requester,
            quantity=2,
            purpose="Routine maintenance",
            status=RequestStatus.APPROVED,
        )

    def test_issue_transaction_carries_requester_department(self):
        self.client.force_login(self.manager)
        response = self.client.get(reverse("requestsystem:issue", args=[self.request.id]))

        self.assertEqual(response.status_code, 302)
        txn = self.item.transactions.get(reference=str(self.request.id)[:8])
        self.assertEqual(txn.department, self.department)
        self.assertEqual(txn.quantity, 2)

    def test_dashboard_department_usage_shows_exact_details(self):
        self.client.force_login(self.manager)
        self.client.get(reverse("requestsystem:issue", args=[self.request.id]))

        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 200)
        dept_usage = response.context["dept_usage"]

        self.assertEqual(len(dept_usage), 1)
        self.assertEqual(dept_usage[0]["department_code"], "MNT")
        self.assertEqual(dept_usage[0]["department_name"], "Maintenance")
        self.assertEqual(dept_usage[0]["department_label"], "MNT - Maintenance")
        self.assertEqual(dept_usage[0]["total"], 2)
