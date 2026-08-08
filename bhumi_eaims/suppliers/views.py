from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from common.permissions import ADMIN_OR_MANAGER, ALL_ROLES, role_required

from .forms import SupplierForm
from .models import Supplier


@role_required(*ALL_ROLES)
def supplier_list(request):
    q = request.GET.get("q", "").strip()
    qs = Supplier.objects.all()
    if q:
        qs = qs.filter(name__icontains=q) | qs.filter(contact_person__icontains=q)
    return render(request, "suppliers/list.html", {"suppliers": qs, "query": q})


@role_required(*ADMIN_OR_MANAGER)
def supplier_create(request):
    form = SupplierForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        s = form.save(commit=False)
        s.created_by = request.user
        s.updated_by = request.user
        s.save()
        messages.success(request, f"Supplier '{s.name}' added.")
        return redirect("suppliers:list")
    return render(request, "suppliers/form.html", {"form": form, "action": "Create"})


@role_required(*ADMIN_OR_MANAGER)
def supplier_edit(request, pk):
    s = get_object_or_404(Supplier, pk=pk)
    form = SupplierForm(request.POST or None, instance=s)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by = request.user
        obj.save()
        messages.success(request, "Supplier updated.")
        return redirect("suppliers:list")
    return render(request, "suppliers/form.html",
                  {"form": form, "action": "Edit", "obj": s})


@role_required(*ADMIN_OR_MANAGER)
def supplier_delete(request, pk):
    s = get_object_or_404(Supplier, pk=pk)
    s.is_active = False
    s.save(update_fields=["is_active"])
    messages.info(request, "Supplier deactivated.")
    return redirect("suppliers:list")
