"""HTML views for inventory items."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from common.constants import PAGINATION_SIZE
from common.permissions import ADMIN_OR_MANAGER, ALL_ROLES, role_required

from .forms import (
    ItemDocumentForm, ItemForm, ItemImageForm, PurchaseRecommendationForm,
)
from .models import Item, ItemDocument, ItemImage, PurchaseRecommendation


@role_required(*ALL_ROLES)
def item_list(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    status = request.GET.get("status", "")
    stock = request.GET.get("stock", "")

    qs = Item.objects.select_related(
        "category", "subcategory", "supplier", "warehouse",
    ).prefetch_related("images")

    if query:
        qs = qs.filter(
            Q(name__icontains=query)
            | Q(item_code__icontains=query)
            | Q(serial_number__icontains=query)
            | Q(part_number__icontains=query)
            | Q(barcode_value__icontains=query)
            | Q(brand__icontains=query),
        )
    if category:
        qs = qs.filter(category_id=category)
    if status:
        qs = qs.filter(status=status)

    items = list(qs)
    if stock:
        items = [i for i in items if i.stock_health == stock]

    paginator = Paginator(items, PAGINATION_SIZE)
    page = paginator.get_page(request.GET.get("page"))

    from categories.models import Category
    from common.choices import InventoryStatus

    return render(request, "inventory/list.html", {
        "page": page,
        "query": query,
        "category_id": category,
        "status_value": status,
        "stock_value": stock,
        "categories": Category.objects.filter(is_active=True),
        "status_choices": InventoryStatus.choices,
    })


@role_required(*ALL_ROLES)
def item_detail(request, pk):
    item = get_object_or_404(
        Item.objects.select_related("category", "subcategory",
                                    "supplier", "warehouse")
        .prefetch_related("images", "documents"),
        pk=pk,
    )
    transactions = item.transactions.select_related("user", "department")[:25]
    return render(request, "inventory/detail.html", {
        "item": item,
        "transactions": transactions,
    })


@role_required(*ADMIN_OR_MANAGER)
def item_create(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.created_by = request.user
        item.updated_by = request.user
        item.save()
        messages.success(request, f"Item '{item.name}' created.")
        return redirect("inventory:detail", pk=item.pk)
    return render(request, "inventory/form.html",
                  {"form": form, "action": "Create"})


@role_required(*ADMIN_OR_MANAGER)
def item_edit(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = ItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by = request.user
        obj.save()
        messages.success(request, "Item updated.")
        return redirect("inventory:detail", pk=obj.pk)
    return render(request, "inventory/form.html",
                  {"form": form, "action": "Edit", "item": item})


@role_required(*ADMIN_OR_MANAGER)
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk)
    item.is_active = False
    item.status = "DISPOSED"
    item.save(update_fields=["is_active", "status"])
    messages.info(request, f"Item '{item.name}' marked disposed / inactive.")
    return redirect("inventory:list")


# ---------- images ----------
@role_required(*ADMIN_OR_MANAGER)
def item_add_image(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = ItemImageForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        img = form.save(commit=False)
        img.item = item
        img.created_by = request.user
        img.updated_by = request.user
        if img.is_primary:
            item.images.update(is_primary=False)
        img.save()
        messages.success(request, "Image uploaded.")
        return redirect("inventory:detail", pk=item.pk)
    return render(request, "inventory/image_form.html",
                  {"form": form, "item": item})


@role_required(*ADMIN_OR_MANAGER)
def item_delete_image(request, pk):
    image = get_object_or_404(ItemImage, pk=pk)
    item_pk = image.item.pk
    image.delete()
    messages.info(request, "Image removed.")
    return redirect("inventory:detail", pk=item_pk)


# ---------- documents ----------
@role_required(*ADMIN_OR_MANAGER)
def item_add_document(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = ItemDocumentForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        doc = form.save(commit=False)
        doc.item = item
        doc.created_by = request.user
        doc.updated_by = request.user
        doc.save()
        messages.success(request, "Document uploaded.")
        return redirect("inventory:detail", pk=item.pk)
    return render(request, "inventory/document_form.html",
                  {"form": form, "item": item})


@role_required(*ADMIN_OR_MANAGER)
def item_delete_document(request, pk):
    doc = get_object_or_404(ItemDocument, pk=pk)
    item_pk = doc.item.pk
    doc.delete()
    messages.info(request, "Document removed.")
    return redirect("inventory:detail", pk=item_pk)


# ---------- purchase recommendations ----------
@role_required(*ALL_ROLES)
def recommendation_create(request):
    form = PurchaseRecommendationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        rec = form.save(commit=False)
        rec.requester = request.user
        rec.created_by = request.user
        rec.updated_by = request.user
        rec.save()
        messages.success(request, "Purchase recommendation submitted.")
        return redirect("inventory:recommendation_list")
    return render(request, "inventory/recommendation_form.html", {"form": form})


@role_required(*ALL_ROLES)
def recommendation_list(request):
    qs = PurchaseRecommendation.objects.select_related("requester").all()
    return render(request, "inventory/recommendation_list.html",
                  {"recommendations": qs})


@role_required(*ADMIN_OR_MANAGER)
def recommendation_review(request, pk):
    rec = get_object_or_404(PurchaseRecommendation, pk=pk)
    rec.reviewed = not rec.reviewed
    rec.updated_by = request.user
    rec.save(update_fields=["reviewed", "updated_by"])
    messages.success(request, "Recommendation status toggled.")
    return redirect("inventory:recommendation_list")


@role_required(*ALL_ROLES)
def item_labels(request, pk):
    """Printable QR + Barcode label for an item."""
    item = get_object_or_404(Item, pk=pk)
    return render(request, "inventory/labels.html", {"item": item})
