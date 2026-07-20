from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from accounts.models import User


class ProfileUpdateForm(forms.ModelForm):
    """Foydalanuvchi (Tarbiyachi/Ota-ona) o'z profilini tahrirlash formasi."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "phone_number", "address", "avatar"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control form-control-premium"}),
            "last_name": forms.TextInput(attrs={"class": "form-control form-control-premium"}),
            "email": forms.EmailInput(attrs={"class": "form-control form-control-premium"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control form-control-premium", "placeholder": "+998901234567"}),
            "address": forms.TextInput(attrs={"class": "form-control form-control-premium"}),
            "avatar": forms.ClearableFileInput(attrs={"class": "form-control form-control-premium"}),
        }


class ProfilePasswordChangeForm(PasswordChangeForm):
    """Profil sahifasidan parolni o'zgartirish formasi."""

    old_password = forms.CharField(
        label="Joriy parol",
        widget=forms.PasswordInput(attrs={"class": "form-control form-control-premium"}),
    )
    new_password1 = forms.CharField(
        label="Yangi parol",
        widget=forms.PasswordInput(attrs={"class": "form-control form-control-premium"}),
    )
    new_password2 = forms.CharField(
        label="Yangi parolni tasdiqlang",
        widget=forms.PasswordInput(attrs={"class": "form-control form-control-premium"}),
    )
