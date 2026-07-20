from django import forms

from .models import SalaryRecord


class SalaryRecordForm(forms.ModelForm):
    class Meta:
        model = SalaryRecord
        fields = ["base_amount", "bonus", "penalty", "note"]
        widgets = {
            "base_amount": forms.NumberInput(attrs={"class": "form-control form-control-premium", "step": "1000"}),
            "bonus": forms.NumberInput(attrs={"class": "form-control form-control-premium", "step": "1000"}),
            "penalty": forms.NumberInput(attrs={"class": "form-control form-control-premium", "step": "1000"}),
            "note": forms.Textarea(attrs={"class": "form-control form-control-premium", "rows": 3}),
        }

    def clean(self):
        cleaned = super().clean()
        for field in ("base_amount", "bonus", "penalty"):
            value = cleaned.get(field)
            if value is not None and value < 0:
                self.add_error(field, "Manfiy son bo'lishi mumkin emas.")
        return cleaned
