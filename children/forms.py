from django import forms
from accounts.models import User
from groups.models import Group
from .models import Child

PREMIUM_TEXT = {"class": "form-control form-control-premium"}
PREMIUM_SELECT = {"class": "form-select form-control-premium"}


class ChildForm(forms.ModelForm):
    class Meta:
        model = Child
        fields = [
            "first_name", "last_name", "middle_name", "birth_date", "gender", "photo",
            "parent", "group", "teacher", "enrollment_date", "is_active",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "last_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "middle_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "birth_date": forms.DateInput(attrs={**PREMIUM_TEXT, "type": "date"}),
            "gender": forms.Select(attrs=PREMIUM_SELECT),
            "photo": forms.ClearableFileInput(attrs={"class": "form-control form-control-premium"}),
            "parent": forms.Select(attrs=PREMIUM_SELECT),
            "group": forms.Select(attrs=PREMIUM_SELECT),
            "teacher": forms.Select(attrs=PREMIUM_SELECT),
            "enrollment_date": forms.DateInput(attrs={**PREMIUM_TEXT, "type": "date"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {"is_active": "Faol"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["parent"].queryset = User.objects.filter(role=User.Role.PARENT)
        self.fields["parent"].empty_label = "— Ota-onani tanlang —"
        self.fields["group"].queryset = Group.objects.filter(is_active=True)
        self.fields["group"].required = False
        self.fields["group"].empty_label = "— Guruh tanlanmagan —"
        self.fields["teacher"].queryset = User.objects.filter(role=User.Role.TEACHER, is_active=True)
        self.fields["teacher"].required = False
        self.fields["teacher"].empty_label = "— Tarbiyachi tanlanmagan —"
