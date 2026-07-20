from django import forms
from accounts.models import User
from .models import Group

PREMIUM_TEXT = {"class": "form-control form-control-premium"}
PREMIUM_SELECT = {"class": "form-select form-control-premium"}


class GroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = [
            "name", "code", "min_age", "max_age", "max_children",
            "teacher", "description", "is_active",
        ]
        widgets = {
            "name": forms.TextInput(attrs={**PREMIUM_TEXT, "placeholder": "Masalan: Quyoshcha"}),
            "code": forms.TextInput(attrs={**PREMIUM_TEXT, "placeholder": "Masalan: GR-01"}),
            "min_age": forms.NumberInput(attrs={**PREMIUM_TEXT, "min": 0, "max": 10}),
            "max_age": forms.NumberInput(attrs={**PREMIUM_TEXT, "min": 0, "max": 10}),
            "max_children": forms.NumberInput(attrs={**PREMIUM_TEXT, "min": 1}),
            "teacher": forms.Select(attrs=PREMIUM_SELECT),
            "description": forms.Textarea(attrs={**PREMIUM_TEXT, "rows": 3}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {"is_active": "Faol"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["teacher"].queryset = User.objects.filter(role=User.Role.TEACHER, is_active=True)
        self.fields["teacher"].required = False
        self.fields["teacher"].empty_label = "— Tarbiyachi tanlanmagan —"

    def clean_code(self):
        code = self.cleaned_data["code"].strip().upper()
        qs = Group.objects.filter(code__iexact=code)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Bu guruh kodi band. Iltimos, boshqa kod tanlang.")
        return code

    def clean(self):
        cleaned_data = super().clean()
        min_age = cleaned_data.get("min_age")
        max_age = cleaned_data.get("max_age")
        if min_age is not None and max_age is not None and min_age > max_age:
            raise forms.ValidationError("Yosh oralig'i noto'g'ri: 'dan' qiymati 'gacha'dan katta bo'lmasligi kerak.")
        return cleaned_data
