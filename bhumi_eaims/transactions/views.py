from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import redirect, render

from common.constants import PAGINATION_SIZE
from common.permissions import ADMIN_OR_MANAGER, ALL_ROLES, role_required

from .forms import StockMovementForm
from .models import StockTransaction
from .services import record_movement


@role_required(*ALL_ROLES)
def transaction_list(request):
    q = request.GET.get("q", "").strip()
    txn_type = request.GET.get("type", "")
    qs = StockTransaction.objects.select_related("item", "user", "department")

    if q:
        qs = qs.filter(item__name__icontains=q) | qs.filter(
            item__item_code__icontains=q,
        )
    if txn_type:
        qs = qs.filter(txn_type=txn_type)

    paginator = Paginator(qs, PAGINATION_SIZE)
    page = paginator.get_page(request.GET.get("page"))
    from common.choices import TransactionType
    return render(request, "transactions/list.html", {
        "page": page,
        "query": q,
        "type_value": txn_type,
        "type_choices": TransactionType.choices,
    })


@role_required(*ADMIN_OR_MANAGER)
def stock_movement(request):
    form = StockMovementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        txn = record_movement(
            item=form.cleaned_data["item"],
            txn_type=form.cleaned_data["txn_type"],
            quantity=form.cleaned_data["quantity"],
            user=request.user,
            department=form.cleaned_data.get("department"),
            reason=form.cleaned_data.get("reason") or "",
            reference=form.cleaned_data.get("reference") or "",
        )
        messages.success(request,
                         f"{txn.get_txn_type_display()} recorded for "
                         f"{txn.item.name} · new stock: {txn.new_stock}")
        return redirect("transactions:list")
    return render(request, "transactions/form.html", {"form": form})
