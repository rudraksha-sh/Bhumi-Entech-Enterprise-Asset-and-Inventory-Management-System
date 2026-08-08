from django import forms
from .models import Supplier


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ["name", "gst_number", "contact_person", "phone", "email",
                  "address", "website", "notes"]
        widgets = {
            f: forms.TextInput(attrs={"class": "form-control"})
            for f in ["name", "gst_number", "contact_person", "phone",
                      "email", "website"]
        }
        widgets["address"] = forms.Textarea(attrs={"class": "form-control", "rows": 2})
        widgets["notes"] = forms.Textarea(attrs={"class": "form-control", "rows": 3})
