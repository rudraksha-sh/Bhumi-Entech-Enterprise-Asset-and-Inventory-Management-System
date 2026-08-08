from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from common.permissions import ADMIN_OR_MANAGER, ALL_ROLES, role_required

from .forms import WarehouseForm
from .models import Warehouse


@role_required(*ALL_ROLES)
def warehouse_list(request):
    q = request.GET.get("q", "").strip()
    qs = Warehouse.objects.all()
    if q:
        qs = qs.filter(name__icontains=q) | qs.filter(location__icontains=q)
    return render(request, "warehouse/list.html", {"warehouses": qs, "query": q})


@role_required(*ADMIN_OR_MANAGER)
def warehouse_create(request):
    form = WarehouseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        w = form.save(commit=False)
        w.created_by = request.user
        w.updated_by = request.user
        w.save()
        messages.success(request, f"Warehouse '{w.name}' created.")
        return redirect("warehouse:list")
    return render(request, "warehouse/form.html", {"form": form, "action": "Create"})


@role_required(*ADMIN_OR_MANAGER)
def warehouse_edit(request, pk):
    w = get_object_or_404(Warehouse, pk=pk)
    form = WarehouseForm(request.POST or None, instance=w)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by = request.user
        obj.save()
        messages.success(request, "Warehouse updated.")
        return redirect("warehouse:list")
    return render(request, "warehouse/form.html",
                  {"form": form, "action": "Edit", "obj": w})


@role_required(*ADMIN_OR_MANAGER)
def warehouse_delete(request, pk):
    w = get_object_or_404(Warehouse, pk=pk)
    w.is_active = False
    w.save(update_fields=["is_active"])
    messages.info(request, "Warehouse deactivated.")
    return redirect("warehouse:list")
