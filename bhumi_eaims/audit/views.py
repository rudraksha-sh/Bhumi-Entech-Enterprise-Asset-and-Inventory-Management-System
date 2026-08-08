import csv
from datetime import timedelta

from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.dateparse import parse_datetime
from django.utils import timezone

from common.constants import PAGINATION_SIZE
from common.permissions import ADMIN_ONLY, role_required

from .models import AuditLog


@role_required(*ADMIN_ONLY)
def audit_list(request):
    q = request.GET.get("q", "").strip()
    qs = AuditLog.objects.select_related("user").all()
    work = request.GET.get("work", "").strip()
    path = request.GET.get("path", "").strip()

    filters = Q()
    if q:
        filters &= (
            Q(module__icontains=q)
            | Q(path__icontains=q)
            | Q(description__icontains=q)
        )
    if work:
        filters &= Q(module=work)
    if path:
        filters &= Q(path=path)

    if filters:
        qs = qs.filter(filters)

    work_choices = [
        value for value in AuditLog.objects.order_by("module")
        .values_list("module", flat=True).distinct() if value
    ]
    path_choices = [
        value for value in AuditLog.objects.order_by("path")
        .values_list("path", flat=True).distinct() if value
    ]

    now = timezone.now()
    paginator = Paginator(qs, PAGINATION_SIZE)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "audit/list.html", {
        "page": page,
        "query": q,
        "work_value": work,
        "path_value": path,
        "work_choices": work_choices,
        "path_choices": path_choices,
        "download_start": timezone.localtime(now - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M"),
        "download_end": timezone.localtime(now).strftime("%Y-%m-%dT%H:%M"),
    })


@role_required(*ADMIN_ONLY)
def audit_export(request):
    def _coerce_local_datetime(raw_value: str | None, *, is_end: bool = False):
        if not raw_value:
            return None
        parsed = parse_datetime(raw_value)
        if parsed is None:
            return None
        if timezone.is_naive(parsed):
            parsed = timezone.make_aware(parsed, timezone.get_current_timezone())
        if raw_value and len(raw_value) == 16 and parsed.second == 0 and parsed.microsecond == 0:
            if is_end:
                parsed = parsed.replace(second=59, microsecond=999999)
        return parsed

    now = timezone.now()
    default_start = now - timedelta(days=30)
    start_date = _coerce_local_datetime(request.GET.get("start")) or default_start
    end_date = _coerce_local_datetime(request.GET.get("end"), is_end=True) or now

    if end_date < start_date:
        start_date, end_date = end_date, start_date

    qs = AuditLog.objects.select_related("user").filter(
        timestamp__gte=start_date,
        timestamp__lte=end_date,
    )

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = (
        f'attachment; filename="audit_logs_{timezone.now():%Y%m%d_%H%M%S}.csv"'
    )

    writer = csv.writer(response)
    writer.writerow([
        "Timestamp",
        "User",
        "Action",
        "Module",
        "Method",
        "Path",
        "IP Address",
        "User Agent",
        "Description",
    ])
    for log in qs.order_by("timestamp"):
        writer.writerow([
            log.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            log.user.full_name if log.user else "anon",
            log.get_action_display(),
            log.module,
            log.method,
            log.path,
            log.ip_address or "",
            log.user_agent,
            log.description,
        ])

    return response
