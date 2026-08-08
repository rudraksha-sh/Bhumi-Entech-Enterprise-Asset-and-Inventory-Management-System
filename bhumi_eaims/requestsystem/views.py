"""Request lifecycle views: create, approve, reject, issue, return."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from common.choices import RequestStatus, TransactionType, UserRole
from common.constants import PAGINATION_SIZE
from common.permissions import ADMIN_OR_MANAGER, ALL_ROLES, role_required
from notifications.services import notify
from transactions.services import record_movement

from .forms import InventoryRequestForm, RejectionForm, ReturnForm
from .models import InventoryRequest


@role_required(*ALL_ROLES)
def request_list(request):
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    qs = InventoryRequest.objects.select_related(
        "item", "requester", "reviewed_by")

    if request.user.role == UserRole.ENGINEER and not request.user.is_superuser:
        qs = qs.filter(requester=request.user)
    if q:
        qs = qs.filter(item__name__icontains=q) | qs.filter(
            purpose__icontains=q,
        )
    if status:
        qs = qs.filter(status=status)

    paginator = Paginator(qs, PAGINATION_SIZE)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "requestsystem/list.html", {
        "page": page,
        "query": q,
        "status_value": status,
        "status_choices": RequestStatus.choices,
    })


@role_required(*ALL_ROLES)
def request_detail(request, pk):
    req = get_object_or_404(
        InventoryRequest.objects.select_related(
            "item", "requester", "reviewed_by"),
        pk=pk,
    )
    return render(request, "requestsystem/detail.html", {"req": req})


@role_required(*ALL_ROLES)
def request_create(request):
    form = InventoryRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        req = form.save(commit=False)
        req.requester = request.user
        req.created_by = request.user
        req.updated_by = request.user
        req.save()
        notify.new_request(req)
        messages.success(request, "Your request has been submitted.")
        return redirect("requestsystem:list")
    return render(request, "requestsystem/form.html", {"form": form})


@role_required(*ADMIN_OR_MANAGER)
def request_approve(request, pk):
    req = get_object_or_404(InventoryRequest, pk=pk)
    if req.status != RequestStatus.PENDING:
        messages.error(request, "Only pending requests can be approved.")
        return redirect("requestsystem:detail", pk=pk)
    if req.item.available_stock < req.quantity:
        messages.error(request,
                       f"Not enough available stock ({req.item.available_stock}).")
        return redirect("requestsystem:detail", pk=pk)

    req.status = RequestStatus.APPROVED
    req.reviewed_by = request.user
    req.reviewed_at = timezone.now()
    req.updated_by = request.user
    req.item.reserved_stock += req.quantity
    req.item.save(update_fields=["reserved_stock"])
    req.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_by"])
    notify.request_approved(req)
    messages.success(request, "Request approved. Stock reserved.")
    return redirect("requestsystem:detail", pk=pk)


@role_required(*ADMIN_OR_MANAGER)
def request_reject(request, pk):
    req = get_object_or_404(InventoryRequest, pk=pk)
    form = RejectionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        req.status = RequestStatus.REJECTED
        req.rejection_reason = form.cleaned_data["rejection_reason"]
        req.reviewed_by = request.user
        req.reviewed_at = timezone.now()
        req.updated_by = request.user
        req.save()
        notify.request_rejected(req)
        messages.info(request, "Request rejected.")
        return redirect("requestsystem:detail", pk=pk)
    return render(request, "requestsystem/reject.html",
                  {"form": form, "req": req})


@role_required(*ADMIN_OR_MANAGER)
def request_issue(request, pk):
    req = get_object_or_404(InventoryRequest, pk=pk)
    if req.status != RequestStatus.APPROVED:
        messages.error(request, "Only approved requests can be issued.")
        return redirect("requestsystem:detail", pk=pk)

    # release reservation, then issue.
    req.item.reserved_stock = max(req.item.reserved_stock - req.quantity, 0)
    req.item.save(update_fields=["reserved_stock"])
    record_movement(
        item=req.item, txn_type=TransactionType.ISSUE,
        quantity=req.quantity, user=request.user,
        department=req.requester.department or request.user.department,
        reason=req.purpose, reference=str(req.id)[:8],
    )
    req.status = RequestStatus.ISSUED
    req.issue_date = timezone.now()
    req.updated_by = request.user
    req.save(update_fields=["status", "issue_date", "updated_by"])
    messages.success(request, "Item issued and stock updated.")
    return redirect("requestsystem:detail", pk=pk)


@role_required(*ADMIN_OR_MANAGER)
def request_return(request, pk):
    req = get_object_or_404(InventoryRequest, pk=pk)
    if req.status != RequestStatus.ISSUED:
        messages.error(request, "Only issued items can be returned.")
        return redirect("requestsystem:detail", pk=pk)

    form = ReturnForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        record_movement(
            item=req.item, txn_type=TransactionType.RETURN,
            quantity=req.quantity, user=request.user,
            reason=f"Return · {form.cleaned_data['return_condition']}",
            reference=str(req.id)[:8],
        )
        req.status = RequestStatus.RETURNED
        req.actual_return_date = timezone.now()
        req.return_condition = form.cleaned_data["return_condition"]
        req.damage_report = form.cleaned_data.get("damage_report", "")
        req.updated_by = request.user
        req.save()
        messages.success(request, "Item returned successfully.")
        return redirect("requestsystem:detail", pk=pk)

    return render(request, "requestsystem/return.html",
                  {"form": form, "req": req})


@role_required(*ALL_ROLES)
def request_cancel(request, pk):
    req = get_object_or_404(InventoryRequest, pk=pk)
    if req.requester != request.user and not request.user.is_super_admin:
        messages.error(request, "You cannot cancel this request.")
        return redirect("requestsystem:detail", pk=pk)
    if req.status not in (RequestStatus.PENDING, RequestStatus.APPROVED):
        messages.error(request, "This request cannot be cancelled.")
        return redirect("requestsystem:detail", pk=pk)

    if req.status == RequestStatus.APPROVED:
        req.item.reserved_stock = max(req.item.reserved_stock - req.quantity, 0)
        req.item.save(update_fields=["reserved_stock"])

    req.status = RequestStatus.CANCELLED
    req.updated_by = request.user
    req.save(update_fields=["status", "updated_by"])
    messages.info(request, "Request cancelled.")
    return redirect("requestsystem:list")
