from django import forms
from groups.models import Group


class BroadcastNotificationForm(forms.Form):
    SCOPE_ALL_PARENTS = "all"
    SCOPE_GROUP = "group"
    SCOPE_ALL_TEACHERS = "all_teachers"
    SCOPE_CHOICES = [
        (SCOPE_ALL_PARENTS, "Barcha ota-onalarga"),
        (SCOPE_GROUP, "Tanlangan guruh ota-onalariga"),
        (SCOPE_ALL_TEACHERS, "Barcha tarbiyachilarga"),
    ]

    scope = forms.ChoiceField(
        choices=SCOPE_CHOICES, widget=forms.RadioSelect, initial=SCOPE_ALL_PARENTS
    )
    group = forms.ModelChoiceField(
        queryset=Group.objects.filter(is_active=True), required=False,
        widget=forms.Select(attrs={"class": "form-select form-control-premium"}),
    )
    title = forms.CharField(
        max_length=200, widget=forms.TextInput(attrs={"class": "form-control form-control-premium"})
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={"class": "form-control form-control-premium", "rows": 4})
    )

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("scope") == self.SCOPE_GROUP and not cleaned.get("group"):
            raise forms.ValidationError("Guruhni tanlash shart.")
        return cleaned
