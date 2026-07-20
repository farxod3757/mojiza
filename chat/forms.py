from django import forms

from .models import Message


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["text", "attachment"]
        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control-premium chat-input", "rows": 1,
                "placeholder": "Xabar yozing...", "autocomplete": "off",
            }),
            "attachment": forms.ClearableFileInput(attrs={"class": "d-none", "id": "chat-file-input"}),
        }

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("text") and not cleaned.get("attachment"):
            raise forms.ValidationError("Xabar matni yoki fayl biriktiring.")
        return cleaned
