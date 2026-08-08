from django import forms

from inventory.models import Item

from .models import InventoryRequest


class InventoryRequestForm(forms.ModelForm):
    class Meta:
        model = InventoryRequest
        fields = ["item", "quantity", "purpose", "priority",
                  "current_location", "nature", "expected_return_date",
                  "remarks"]
        widgets = {
            "purpose": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "remarks": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "expected_return_date": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["item"].queryset = Item.objects.filter(is_active=True)
        for name, field in self.fields.items():
            if name in ("purpose", "remarks", "expected_return_date"):
                continue
            css = "form-select" if isinstance(field.widget, forms.Select) \
                else "form-control"
            field.widget.attrs["class"] = css


class RejectionForm(forms.Form):
    rejection_reason = forms.CharField(
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        min_length=5,
    )


class ReturnForm(forms.Form):
    return_condition = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    damage_report = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    )
