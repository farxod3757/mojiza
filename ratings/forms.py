from django import forms
from .models import TeacherRating

WIDGET_CLASS = "form-control form-control-premium"

STAR_CHOICES = [(i, f"{i} ⭐") for i in range(1, 6)]


class TeacherRatingForm(forms.ModelForm):
    stars = forms.ChoiceField(
        choices=STAR_CHOICES, widget=forms.RadioSelect,
    )

    class Meta:
        model = TeacherRating
        fields = ["stars", "comment"]
        widgets = {
            "comment": forms.Textarea(attrs={"class": WIDGET_CLASS, "rows": 3, "placeholder": "Qisqa izoh (ixtiyoriy)"}),
        }
