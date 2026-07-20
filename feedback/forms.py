from django import forms
from .models import Feedback

WIDGET_CLASS = "form-control form-control-premium"


class FeedbackCreateForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["kind", "subject", "message"]
        widgets = {
            "kind": forms.Select(attrs={"class": "form-select form-control-premium"}),
            "subject": forms.TextInput(attrs={"class": WIDGET_CLASS, "placeholder": "Mavzu"}),
            "message": forms.Textarea(attrs={"class": WIDGET_CLASS, "rows": 4, "placeholder": "Xabaringizni yozing..."}),
        }


class FeedbackReplyForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["admin_reply"]
        widgets = {
            "admin_reply": forms.Textarea(attrs={"class": WIDGET_CLASS, "rows": 4, "placeholder": "Javobingizni yozing..."}),
        }
