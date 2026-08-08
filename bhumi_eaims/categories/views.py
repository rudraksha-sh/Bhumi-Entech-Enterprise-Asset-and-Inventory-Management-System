from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from common.permissions import ADMIN_OR_MANAGER, ALL_ROLES, role_required

from .forms import CategoryForm, SubCategoryForm
from .models import Category, SubCategory


@role_required(*ALL_ROLES)
def category_list(request):
    q = request.GET.get("q", "").strip()
    categories = Category.objects.prefetch_related("subcategories").all()
    if q:
        categories = categories.filter(name__icontains=q)
    return render(request, "categories/list.html",
                  {"categories": categories, "query": q})


@role_required(*ADMIN_OR_MANAGER)
def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        c = form.save(commit=False)
        c.created_by = request.user
        c.updated_by = request.user
        c.save()
        messages.success(request, f"Category '{c.name}' created.")
        return redirect("categories:list")
    return render(request, "categories/form.html", {"form": form, "action": "Create"})


@role_required(*ADMIN_OR_MANAGER)
def category_edit(request, pk):
    c = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, instance=c)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by = request.user
        obj.save()
        messages.success(request, "Category updated.")
        return redirect("categories:list")
    return render(request, "categories/form.html",
                  {"form": form, "action": "Edit", "obj": c})


@role_required(*ADMIN_OR_MANAGER)
def subcategory_create(request):
    form = SubCategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        s = form.save(commit=False)
        s.created_by = request.user
        s.updated_by = request.user
        s.save()
        messages.success(request, f"Subcategory '{s.name}' created.")
        return redirect("categories:list")
    return render(request, "categories/sub_form.html",
                  {"form": form, "action": "Create"})


@role_required(*ADMIN_OR_MANAGER)
def subcategory_edit(request, pk):
    s = get_object_or_404(SubCategory, pk=pk)
    form = SubCategoryForm(request.POST or None, instance=s)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by = request.user
        obj.save()
        messages.success(request, "Subcategory updated.")
        return redirect("categories:list")
    return render(request, "categories/sub_form.html",
                  {"form": form, "action": "Edit", "obj": s})
