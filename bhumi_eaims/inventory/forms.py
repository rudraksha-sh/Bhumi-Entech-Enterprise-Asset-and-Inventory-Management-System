from django import forms

from .models import Item, ItemDocument, ItemImage, PurchaseRecommendation


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = [
            "item_code", "name", "category", "subcategory", "description",
            "brand", "model", "serial_number", "part_number", "manufacturer",
            "supplier", "warehouse", "location",
            "current_stock", "minimum_stock", "maximum_stock", "reorder_quantity",
            "unit", "purchase_price", "current_value",
            "purchase_date", "warranty_expiry", "status", "remarks",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "remarks": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "purchase_date": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}),
            "warranty_expiry": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name in ("description", "remarks",
                        "purchase_date", "warranty_expiry"):
                continue
            css = "form-select" if isinstance(field.widget, forms.Select) \
                else "form-control"
            field.widget.attrs["class"] = css
        self.fields["item_code"].required = False
        self.fields["item_code"].help_text = "Leave blank to auto-generate."


class ItemImageForm(forms.ModelForm):
    class Meta:
        model = ItemImage
        fields = ["image", "caption", "is_primary"]
        widgets = {
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "caption": forms.TextInput(attrs={"class": "form-control"}),
        }


class ItemDocumentForm(forms.ModelForm):
    class Meta:
        model = ItemDocument
        fields = ["kind", "title", "file", "notes"]
        widgets = {
            "kind": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }


class PurchaseRecommendationForm(forms.ModelForm):
    class Meta:
        model = PurchaseRecommendation
        fields = ["product_name", "supplier_name", "quantity",
                  "estimated_price", "purchase_link", "reason"]
        widgets = {
            "product_name": forms.TextInput(attrs={"class": "form-control"}),
            "supplier_name": forms.TextInput(attrs={"class": "form-control"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "estimated_price": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": 0}),
            "purchase_link": forms.URLInput(attrs={"class": "form-control"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
