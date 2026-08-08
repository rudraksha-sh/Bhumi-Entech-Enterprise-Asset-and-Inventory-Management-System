"""PDF / Excel report generation."""
from __future__ import annotations

from datetime import timedelta
from io import BytesIO

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

from common.choices import TransactionType
from common.permissions import ALL_ROLES, role_required
from inventory.models import Item
from requestsystem.models import InventoryRequest
from suppliers.models import Supplier
from transactions.models import StockTransaction


REPORT_TYPES = [
    ("inventory", "Inventory Master"),
    ("low_stock", "Low Stock"),
    ("critical_stock", "Critical Stock"),
    ("dead_stock", "Dead Stock (no movement 60d)"),
    ("fast_moving", "Fast Moving (30d)"),
    ("slow_moving", "Slow Moving (30d)"),
    ("issues", "Issues (30d)"),
    ("returns", "Returns (30d)"),
    ("suppliers", "Suppliers"),
    ("department_usage", "Department Usage (30d)"),
    ("transactions", "All Transactions (30d)"),
]


def _fetch_rows(report_type: str):
    now = timezone.now()
    thirty = now - timedelta(days=30)
    sixty = now - timedelta(days=60)
    items = Item.objects.filter(is_active=True).select_related(
        "category", "supplier", "warehouse")

    if report_type == "inventory":
        head = ["Item Code", "Name", "Category", "Warehouse",
                "Current", "Min", "Max", "Unit", "Value"]
        rows = [[i.item_code, i.name, str(i.category), str(i.warehouse or "-"),
                 i.current_stock, i.minimum_stock, i.maximum_stock,
                 i.get_unit_display(), float(i.current_value)]
                for i in items]

    elif report_type == "low_stock":
        head = ["Item Code", "Name", "Available", "Min", "Reorder Qty", "Threshold Status"]
        rows = [[i.item_code, i.name, i.available_stock,
                 i.minimum_stock, i.reorder_quantity, "Below Reorder"]
                for i in items if i.is_below_reorder_threshold]

    elif report_type == "critical_stock":
        head = ["Item Code", "Name", "Available", "Min", "Reorder Qty"]
        rows = [[i.item_code, i.name, i.available_stock,
                 i.minimum_stock, i.reorder_quantity]
                for i in items if i.is_critical_stock or i.is_out_of_stock]

    elif report_type == "dead_stock":
        active_ids = set(
            StockTransaction.objects.filter(date__gte=sixty)
            .values_list("item_id", flat=True),
        )
        head = ["Item Code", "Name", "Current", "Last Movement (est.)"]
        rows = [[i.item_code, i.name, i.current_stock, "> 60 days ago"]
                for i in items if i.pk not in active_ids and i.current_stock > 0]

    elif report_type in ("fast_moving", "slow_moving"):
        from django.db.models import Sum
        movement = (
            StockTransaction.objects
            .filter(date__gte=thirty, txn_type=TransactionType.ISSUE)
            .values("item__id", "item__item_code", "item__name")
            .annotate(qty=Sum("quantity"))
            .order_by("-qty" if report_type == "fast_moving" else "qty")[:50]
        )
        head = ["Item Code", "Name", "Issued Qty (30d)"]
        rows = [[m["item__item_code"], m["item__name"], m["qty"]]
                for m in movement]

    elif report_type == "issues":
        txns = StockTransaction.objects.filter(
            txn_type=TransactionType.ISSUE, date__gte=thirty,
        ).select_related("item", "user", "department")
        head = ["Date", "Item", "Qty", "User", "Department", "Reason"]
        rows = [[t.date.strftime("%Y-%m-%d %H:%M"), t.item.name, t.quantity,
                 (t.user.full_name if t.user else "-"),
                 (t.department.name if t.department else "-"),
                 t.reason[:60]] for t in txns]

    elif report_type == "returns":
        txns = StockTransaction.objects.filter(
            txn_type=TransactionType.RETURN, date__gte=thirty,
        ).select_related("item", "user")
        head = ["Date", "Item", "Qty", "User", "Reason"]
        rows = [[t.date.strftime("%Y-%m-%d %H:%M"), t.item.name, t.quantity,
                 (t.user.full_name if t.user else "-"),
                 t.reason[:60]] for t in txns]

    elif report_type == "suppliers":
        head = ["Name", "Contact", "Phone", "Email", "GST"]
        rows = [[s.name, s.contact_person, s.phone, s.email, s.gst_number]
                for s in Supplier.objects.filter(is_active=True)]

    elif report_type == "department_usage":
        issue_txns = (
            StockTransaction.objects
            .filter(date__gte=thirty, txn_type=TransactionType.ISSUE)
            .select_related("department")
            .order_by("date")
        )

        request_department_map = {}
        linked_requests = (
            InventoryRequest.objects
            .select_related("requester__department")
            .filter(
                issue_date__isnull=False,
                requester__department__isnull=False,
            )
        )
        for req in linked_requests:
            request_department_map[str(req.id)[:8]] = req.requester.department

        usage = {}
        for txn in issue_txns:
            department = txn.department or request_department_map.get(txn.reference)
            if not department:
                continue
            key = str(department.pk)
            bucket = usage.setdefault(key, {
                "department_code": department.code,
                "department_name": department.name,
                "department_label": f"{department.code} - {department.name}",
                "total": 0,
            })
            bucket["total"] += txn.quantity

        rows = sorted(usage.values(), key=lambda row: row["total"], reverse=True)
        head = ["Department Code", "Department Name", "Department", "Total Issued (30d)"]
        rows = [[r["department_code"], r["department_name"], r["department_label"], r["total"]]
                for r in rows]

    elif report_type == "transactions":
        txns = StockTransaction.objects.filter(
            date__gte=thirty).select_related("item", "user")
        head = ["Date", "Type", "Item", "Qty", "Prev", "New", "User"]
        rows = [[t.date.strftime("%Y-%m-%d %H:%M"), t.get_txn_type_display(),
                 t.item.name, t.quantity, t.previous_stock, t.new_stock,
                 (t.user.full_name if t.user else "-")] for t in txns]
    else:
        head, rows = ["Info"], [["Unknown report type."]]

    return head, rows


@role_required(*ALL_ROLES)
def report_index(request):
    return render(request, "reports/index.html",
                  {"report_types": REPORT_TYPES})


@role_required(*ALL_ROLES)
def export_pdf(request, report_type: str):
    head, rows = _fetch_rows(report_type)
    title = dict(REPORT_TYPES).get(report_type, report_type.title())

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=landscape(A4),
        leftMargin=12 * mm, rightMargin=12 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm,
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph(f"<b>BHUMI EAIMS</b> — {title}", styles["Title"]),
        Paragraph(
            f"Generated {timezone.now():%d %b %Y %H:%M} · "
            f"BHUMI ENTECH EQUIPMENTS PVT. LTD.",
            styles["Normal"],
        ),
        Spacer(1, 8),
    ]
    table_data = [head] + [[str(c) for c in r] for r in rows]
    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B2A4A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.whitesmoke, colors.white]),
    ]))
    story.append(table)
    doc.build(story)

    resp = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    resp["Content-Disposition"] = (
        f'attachment; filename="{report_type}_{timezone.now():%Y%m%d}.pdf"'
    )
    return resp


@role_required(*ALL_ROLES)
def export_excel(request, report_type: str):
    head, rows = _fetch_rows(report_type)
    title = dict(REPORT_TYPES).get(report_type, report_type)

    wb = Workbook()
    ws = wb.active
    ws.title = title[:31] or "Report"
    ws.append(head)
    for r in rows:
        ws.append(list(r))
    for col_idx, _ in enumerate(head, start=1):
        ws.column_dimensions[chr(64 + col_idx)].width = 22

    buffer = BytesIO()
    wb.save(buffer)
    resp = HttpResponse(
        buffer.getvalue(),
        content_type=("application/vnd.openxmlformats-officedocument"
                      ".spreadsheetml.sheet"),
    )
    resp["Content-Disposition"] = (
        f'attachment; filename="{report_type}_{timezone.now():%Y%m%d}.xlsx"'
    )
    return resp
