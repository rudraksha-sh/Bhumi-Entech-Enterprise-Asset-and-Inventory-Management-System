from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import AuditLog
from accounts.models import User


class AuditLogExportTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            username="audit-admin",
            email="audit-admin@example.com",
            password="secret123",
            employee_id="EMP-AUDIT-001",
        )

    def test_admin_can_download_audit_logs_for_selected_period(self):
        recent = AuditLog.objects.create(
            user=self.user,
            action=AuditLog.ACTION_CREATE,
            module="auth",
            method="POST",
            path="/auth/login/",
            description="Recent log",
        )
        older = AuditLog.objects.create(
            user=self.user,
            action=AuditLog.ACTION_CREATE,
            module="inventory",
            method="POST",
            path="/inventory/item/",
            description="Older log",
        )
        AuditLog.objects.filter(pk=older.pk).update(
            timestamp=timezone.now() - timedelta(days=10)
        )

        self.client.force_login(self.user)
        start = (timezone.localtime(timezone.now() - timedelta(days=2))
                 .strftime("%Y-%m-%dT%H:%M"))
        end = timezone.localtime(timezone.now()).strftime("%Y-%m-%dT%H:%M")
        response = self.client.get(reverse("audit:export"), {"start": start, "end": end})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv")
        content = response.content.decode()
        self.assertIn(recent.path, content)
        self.assertNotIn(older.path, content)

    def test_audit_list_filters_by_work_and_path(self):
        AuditLog.objects.create(
            user=self.user,
            action=AuditLog.ACTION_CREATE,
            module="auth",
            method="POST",
            path="/auth/login/",
            description="Auth log",
        )
        AuditLog.objects.create(
            user=self.user,
            action=AuditLog.ACTION_CREATE,
            module="inventory",
            method="POST",
            path="/inventory/item/add/",
            description="Inventory log",
        )

        self.client.force_login(self.user)
        response = self.client.get(reverse("audit:list"), {"work": "auth"})

        self.assertEqual(response.status_code, 200)
        page = response.context["page"]
        self.assertEqual(len(page.object_list), 1)
        self.assertEqual(page.object_list[0].module, "auth")

        response = self.client.get(reverse("audit:list"), {"path": "/inventory/item/add/"})

        self.assertEqual(response.status_code, 200)
        page = response.context["page"]
        self.assertEqual(len(page.object_list), 1)
        self.assertEqual(page.object_list[0].path, "/inventory/item/add/")
