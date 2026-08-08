"""Dashboard KPIs & charts."""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import render
from django.utils import timezone

from common.choices import RequestStatus, TransactionType
from inventory.models import Item
from requestsystem.models import InventoryRequest
from transactions.models import StockTransaction


def _department_usage_rows(days: int = 30, limit: int = 8):
    start_date = timezone.localdate() - timedelta(days=days - 1)
    issue_txns = (
        StockTransaction.objects
        .filter(txn_type=TransactionType.ISSUE, date__date__gte=start_date)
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

    return sorted(usage.values(), key=lambda row: row["total"], reverse=True)[:limit]


def _issue_requester_map():
    requester_map = {}
    linked_requests = (
        InventoryRequest.objects
        .select_related("requester")
        .filter(issue_date__isnull=False)
    )
    for req in linked_requests:
        requester_map[str(req.id)[:8]] = req.requester.full_name
    return requester_map


@login_required
def index(request):
    today = timezone.localdate()
    thirty_days_ago = today - timedelta(days=29)

    items = Item.objects.filter(is_active=True)
    total_items = items.count()
    total_units = items.aggregate(s=Sum("current_stock"))["s"] or 0
    inventory_value = items.aggregate(
        v=Sum(F("current_stock") * F("current_value")))["v"] or Decimal("0")

    # stock-health buckets calculated in Python (uses properties).
    low = critical = out_of_stock = 0
    for i in items.iterator():
        if i.is_out_of_stock:
            out_of_stock += 1
        elif i.is_critical_stock:
            critical += 1
        elif i.is_below_reorder_threshold:
            low += 1

    todays_issues = StockTransaction.objects.filter(
        txn_type=TransactionType.ISSUE, date__date=today,
    ).count()
    todays_returns = StockTransaction.objects.filter(
        txn_type=TransactionType.RETURN, date__date=today,
    ).count()
    pending_requests = InventoryRequest.objects.filter(
        status=RequestStatus.PENDING,
    ).count()

    # 30-day transaction trend (grouped by date).
    trend_qs = (
        StockTransaction.objects
        .filter(date__date__gte=thirty_days_ago)
        .annotate(day=TruncDate("date"))
        .values("day", "txn_type")
        .annotate(total=Count("id"))
        .order_by("day")
    )
    trend_labels = [(thirty_days_ago + timedelta(days=i)).strftime("%d %b")
                    for i in range(30)]
    date_index = {(thirty_days_ago + timedelta(days=i)): i for i in range(30)}
    trend_issue = [0] * 30
    trend_return = [0] * 30
    trend_received = [0] * 30
    for row in trend_qs:
        idx = date_index.get(row["day"])
        if idx is None:
            continue
        if row["txn_type"] == TransactionType.ISSUE:
            trend_issue[idx] = row["total"]
        elif row["txn_type"] == TransactionType.RETURN:
            trend_return[idx] = row["total"]
        elif row["txn_type"] == TransactionType.RECEIVED:
            trend_received[idx] = row["total"]

    dept_usage = _department_usage_rows()
    requester_map = _issue_requester_map()

    recent_txn = list(StockTransaction.objects.select_related(
        "item", "user")[:8]
    )
    for txn in recent_txn:
        if txn.txn_type == TransactionType.ISSUE:
            txn.display_user_name = requester_map.get(txn.reference, txn.user.full_name if txn.user else "—")
        else:
            txn.display_user_name = txn.user.full_name if txn.user else "—"

    recent_requests = InventoryRequest.objects.select_related(
        "item", "requester").order_by("-created_at")[:6]

    reorder_items = [i for i in items if i.reorder_suggested][:6]

    context = {
        "kpi": {
            "total_items": total_items,
            "total_units": total_units,
            "inventory_value": inventory_value,
            "low": low,
            "critical": critical,
            "out_of_stock": out_of_stock,
            "todays_issues": todays_issues,
            "todays_returns": todays_returns,
            "pending_requests": pending_requests,
        },
        "trend": {
            "labels": trend_labels,
            "issue": trend_issue,
            "return_": trend_return,
            "received": trend_received,
        },
        "dept_usage": list(dept_usage),
        "recent_txn": recent_txn,
        "recent_requests": recent_requests,
        "reorder_items": reorder_items,
    }
    return render(request, "dashboard/index.html", context)
