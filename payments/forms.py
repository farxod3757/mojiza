from django import forms
from children.models import Child
from .models import Invoice, PaymentTransaction, PaymentSettings

WIDGET_CLASS = "form-control form-control-premium"


class PaymentSettingsForm(forms.ModelForm):
    class Meta:
        model = PaymentSettings
        fields = ["default_monthly_amount"]
        widgets = {
            "default_monthly_amount": forms.NumberInput(attrs={"class": WIDGET_CLASS}),
        }


class InvoiceCreateForm(forms.ModelForm):
    child = forms.ModelChoiceField(
        queryset=Child.objects.filter(is_active=True),
        widget=forms.Select(attrs={"class": "form-select form-control-premium"}),
    )

    class Meta:
        model = Invoice
        fields = ["child", "month", "total_amount"]
        widgets = {
            "month": forms.TextInput(attrs={"class": WIDGET_CLASS, "placeholder": "2026-07"}),
            "total_amount": forms.NumberInput(attrs={"class": WIDGET_CLASS}),
        }


class PaymentTransactionForm(forms.ModelForm):
    class Meta:
        model = PaymentTransaction
        fields = ["amount", "note"]
        widgets = {
            "amount": forms.NumberInput(attrs={"class": WIDGET_CLASS}),
            "note": forms.TextInput(attrs={"class": WIDGET_CLASS, "placeholder": "Izoh (ixtiyoriy)"}),
        }
