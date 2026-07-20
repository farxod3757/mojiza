from django import forms
from .models import News

WIDGET_CLASS = "form-control form-control-premium"


class NewsForm(forms.ModelForm):
    class Meta:
        model = News
        fields = ["title", "content", "cover_image", "is_published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": WIDGET_CLASS}),
            "content": forms.Textarea(attrs={"class": WIDGET_CLASS, "rows": 6}),
            "cover_image": forms.ClearableFileInput(attrs={"class": WIDGET_CLASS}),
        }
