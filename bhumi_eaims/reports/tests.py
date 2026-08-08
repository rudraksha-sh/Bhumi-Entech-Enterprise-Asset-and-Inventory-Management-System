from io import BytesIO

from django.test import TestCase
from django.urls import reverse

from openpyxl import load_workbook

from accounts.models import User
from categories.models import Category
from common.choices import RequestStatus, UserRole
from department.models import Department
from inventory.models import Item
from requestsystem.models import InventoryRequest
from suppliers.models import Supplier
from warehouse.models import Warehouse


class ReportDownloadAccessTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Maintenance", code="MNT")
        self.manager_user = User.objects.create_user(
            username="store-manager",
            email="store-manager@example.com",
            password="secret123",
            employee_id="EMP-MGR-001",
            role=UserRole.STORE_MANAGER,
        )
        self.management_user = User.objects.create_user(
            username="management-ui",
            email="management-ui@example.com",
            password="secret123",
            employee_id="EMP-MGMT-003",
            role=UserRole.MANAGEMENT,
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

    def test_department_usage_excel_contains_exact_department_details(self):
        requester = User.objects.create_user(
            username="engineer1",
            email="engineer1@example.com",
            password="secret123",
            employee_id="EMP-ENG-001",
            role=UserRole.ENGINEER,
            department=self.department,
        )
        req = InventoryRequest.objects.create(
            item=self.item,
            requester=requester,
            quantity=2,
            purpose="Routine maintenance",
            status=RequestStatus.APPROVED,
        )
        self.client.force_login(self.manager_user)
        self.client.get(reverse("requestsystem:issue", args=[req.id]))

        response = self.client.get(reverse("reports:export_excel", args=["department_usage"]))

        self.assertEqual(response.status_code, 200)
        workbook = load_workbook(BytesIO(response.content))
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))

        self.assertEqual(rows[0], ("Department Code", "Department Name", "Department", "Total Issued (30d)"))
        self.assertIn(("MNT", "Maintenance", "MNT - Maintenance", 2), rows)

    def test_low_stock_excel_contains_threshold_items(self):
        low_item = Item.objects.create(
            item_code="INV-LOW-002",
            name="Threshold Item",
            category=self.item.category,
            supplier=self.item.supplier,
            warehouse=self.item.warehouse,
            current_stock=5,
            minimum_stock=2,
            maximum_stock=20,
            reorder_quantity=5,
        )

        self.client.force_login(self.management_user)
        response = self.client.get(reverse("reports:export_excel", args=["low_stock"]))

        self.assertEqual(response.status_code, 200)
        workbook = load_workbook(BytesIO(response.content))
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))

        self.assertEqual(rows[0], ("Item Code", "Name", "Available", "Min", "Reorder Qty", "Threshold Status"))
        self.assertIn(("INV-LOW-002", "Threshold Item", 5, 2, 5, "Below Reorder"), rows)

    def test_management_user_sees_download_buttons_on_reports_page(self):
        self.client.force_login(self.management_user)
        response = self.client.get(reverse("reports:index"))

        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn(reverse("reports:export_pdf", args=["inventory"]), content)
        self.assertIn(reverse("reports:export_excel", args=["inventory"]), content)

    def test_management_user_can_download_pdf_reports(self):
        self.client.force_login(self.management_user)
        response = self.client.get(reverse("reports:export_pdf", args=["inventory"]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")

    def test_management_user_can_download_excel_reports(self):
        self.client.force_login(self.management_user)
        response = self.client.get(reverse("reports:export_excel", args=["inventory"]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
