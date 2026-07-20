from django import forms
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm, PasswordResetForm
from django.core.exceptions import ValidationError
from .models import User


class CustomPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={
            "class": "form-control form-control-premium",
            "placeholder": "sizning@email.com",
            "autofocus": True,
        }),
    )


class LoginForm(AuthenticationForm):
    """Premium login sahifasi uchun forma — 'Remember me' bilan."""

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-control form-control-premium",
            "placeholder": "Login",
            "autofocus": True,
        }),
        label="Login",
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control form-control-premium",
            "placeholder": "Parol",
            "id": "id_password",
        }),
        label="Parol",
    )
    remember_me = forms.BooleanField(required=False, label="Meni eslab qol", initial=False)

    error_messages = {
        "invalid_login": "Login yoki parol noto'g'ri kiritildi.",
        "inactive": "Bu akkount faol emas. Administrator bilan bog'laning.",
    }


class AdminCreateUserForm(forms.ModelForm):
    """
    Administrator tomonidan yangi Tarbiyachi yoki Ota-ona akkounti yaratish formasi.
    Login va parolni administratorning o'zi belgilaydi.
    """

    password1 = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput(attrs={"class": "form-control form-control-premium"}),
        min_length=8,
    )
    password2 = forms.CharField(
        label="Parolni tasdiqlang",
        widget=forms.PasswordInput(attrs={"class": "form-control form-control-premium"}),
        min_length=8,
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "phone_number", "role", "password1", "password2"]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control form-control-premium"}),
            "first_name": forms.TextInput(attrs={"class": "form-control form-control-premium"}),
            "last_name": forms.TextInput(attrs={"class": "form-control form-control-premium"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control form-control-premium", "placeholder": "+998901234567"}),
            "role": forms.Select(attrs={"class": "form-select form-control-premium"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Administrator faqat Tarbiyachi yoki Ota-ona akkounti yarata oladi
        self.fields["role"].choices = [
            (User.Role.TEACHER, "Tarbiyachi"),
            (User.Role.PARENT, "Ota-ona"),
        ]

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")
        if p1 and p2 and p1 != p2:
            raise ValidationError("Parollar bir-biriga mos kelmadi.")
        return cleaned_data

    def save(self, commit=True, created_by=None):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        user.created_by = created_by
        if commit:
            user.save()
        return user


class CustomSetPasswordForm(SetPasswordForm):
    """Parolni tiklash (forgot password) jarayonida yangi parol kiritish formasi."""

    new_password1 = forms.CharField(
        label="Yangi parol",
        widget=forms.PasswordInput(attrs={"class": "form-control form-control-premium"}),
    )
    new_password2 = forms.CharField(
        label="Yangi parolni tasdiqlang",
        widget=forms.PasswordInput(attrs={"class": "form-control form-control-premium"}),
    )


# =========================================================
# 2-BOSQICH: Ota-ona va Tarbiyachi to'liq boshqaruv formalari
# =========================================================

PREMIUM_TEXT = {"class": "form-control form-control-premium"}
PREMIUM_SELECT = {"class": "form-select form-control-premium"}


class BaseStaffForm(forms.ModelForm):
    """
    ParentForm va TeacherForm uchun umumiy asos: login/parol yaratish yoki
    (parol ixtiyoriy) tahrirlash logikasi, va login/telefon validatsiyasi.
    """

    password1 = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput(attrs=PREMIUM_TEXT),
        required=False,
        min_length=8,
        help_text="Tahrirlashda bo'sh qoldirilsa, parol o'zgarmaydi.",
    )
    password2 = forms.CharField(
        label="Parolni tasdiqlang",
        widget=forms.PasswordInput(attrs=PREMIUM_TEXT),
        required=False,
        min_length=8,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.is_create = self.instance.pk is None
        if self.is_create:
            self.fields["password1"].required = True
            self.fields["password2"].required = True

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        qs = User.objects.filter(username__iexact=username)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Bu login band. Iltimos, boshqa login tanlang.")
        return username

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")
        if p1 or p2:
            if p1 != p2:
                raise ValidationError("Parollar bir-biriga mos kelmadi.")
        return cleaned_data

    def save(self, commit=True, created_by=None):
        user = super().save(commit=False)
        user.role = self.role
        if self.cleaned_data.get("password1"):
            user.set_password(self.cleaned_data["password1"])
        if self.is_create:
            user.created_by = created_by
        if commit:
            user.save()
        return user


class ParentForm(BaseStaffForm):
    """Ota-ona qo'shish / tahrirlash formasi."""

    role = User.Role.PARENT

    class Meta:
        model = User
        fields = [
            "first_name", "last_name", "middle_name", "username",
            "phone_number", "secondary_phone", "email", "address",
            "is_active",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "last_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "middle_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "username": forms.TextInput(attrs=PREMIUM_TEXT),
            "phone_number": forms.TextInput(attrs={**PREMIUM_TEXT, "placeholder": "+998901234567"}),
            "secondary_phone": forms.TextInput(attrs={**PREMIUM_TEXT, "placeholder": "+998901234567"}),
            "email": forms.EmailInput(attrs=PREMIUM_TEXT),
            "address": forms.TextInput(attrs=PREMIUM_TEXT),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {"is_active": "Faol"}


class TeacherForm(BaseStaffForm):
    """Tarbiyachi qo'shish / tahrirlash formasi."""

    role = User.Role.TEACHER

    class Meta:
        model = User
        fields = [
            "first_name", "last_name", "middle_name", "username",
            "phone_number", "experience_years", "position", "avatar",
            "is_active",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "last_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "middle_name": forms.TextInput(attrs=PREMIUM_TEXT),
            "username": forms.TextInput(attrs=PREMIUM_TEXT),
            "phone_number": forms.TextInput(attrs={**PREMIUM_TEXT, "placeholder": "+998901234567"}),
            "experience_years": forms.NumberInput(attrs={**PREMIUM_TEXT, "min": 0}),
            "position": forms.TextInput(attrs={**PREMIUM_TEXT, "placeholder": "Masalan: Katta tarbiyachi"}),
            "avatar": forms.ClearableFileInput(attrs={"class": "form-control form-control-premium"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {"is_active": "Faol"}
