from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from common.permissions import ADMIN_OR_MANAGER, ALL_ROLES, role_required

from .forms import DepartmentForm
from .models import Department


@role_required(*ALL_ROLES)
def department_list(request):
    q = request.GET.get("q", "").strip()
    qs = Department.objects.select_related("manager").all()
    if q:
        qs = qs.filter(name__icontains=q) | qs.filter(code__icontains=q)
    return render(request, "department/list.html",
                  {"departments": qs, "query": q})


@role_required(*ADMIN_OR_MANAGER)
def department_create(request):
    form = DepartmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.save(commit=False)
        d.created_by = request.user
        d.updated_by = request.user
        d.save()
        messages.success(request, f"Department '{d.name}' created.")
        return redirect("department:list")
    return render(request, "department/form.html",
                  {"form": form, "action": "Create"})


@role_required(*ADMIN_OR_MANAGER)
def department_edit(request, pk):
    d = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=d)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by = request.user
        obj.save()
        messages.success(request, f"Department '{obj.name}' updated.")
        return redirect("department:list")
    return render(request, "department/form.html",
                  {"form": form, "action": "Edit", "obj": d})


@role_required(*ADMIN_OR_MANAGER)
def department_delete(request, pk):
    d = get_object_or_404(Department, pk=pk)
    d.is_active = False
    d.status = "INACTIVE"
    d.save(update_fields=["is_active", "status"])
    messages.info(request, f"Department '{d.name}' deactivated.")
    return redirect("department:list")
