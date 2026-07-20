from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models

phone_validator = RegexValidator(
    regex=r"^\+998\d{9}$",
    message="Telefon raqam +998XXXXXXXXX formatida bo'lishi kerak (9 ta raqam).",
)


class User(AbstractUser):
    """
    Tizimning yagona foydalanuvchi modeli. Uch xil rol mavjud:
    Administrator, Tarbiyachi, Ota-ona. Oddiy foydalanuvchilar
    o'zlari ro'yxatdan o'ta olmaydi — akkountni faqat Administrator yaratadi.
    """

    class Role(models.TextChoices):
        ADMIN = "admin", "Administrator"
        TEACHER = "teacher", "Tarbiyachi"
        PARENT = "parent", "Ota-ona"

    role = models.CharField("Rol", max_length=10, choices=Role.choices, default=Role.PARENT)
    middle_name = models.CharField("Sharif (otasining ismi)", max_length=150, blank=True)
    phone_number = models.CharField(
        "Telefon raqam", max_length=20, blank=True, validators=[phone_validator]
    )
    secondary_phone = models.CharField(
        "Qo'shimcha telefon", max_length=20, blank=True, validators=[phone_validator]
    )
    address = models.CharField("Manzil", max_length=255, blank=True)
    avatar = models.ImageField("Profil rasmi", upload_to="avatars/", null=True, blank=True)

    # Telegram bot integratsiyasi uchun (4-bosqich)
    telegram_id = models.BigIntegerField(
        "Telegram ID", unique=True, null=True, blank=True, db_index=True
    )
    telegram_username = models.CharField("Telegram username", max_length=64, blank=True)

    # Faqat Tarbiyachi uchun
    experience_years = models.PositiveSmallIntegerField(
        "Tajribasi (yil)", null=True, blank=True
    )
    position = models.CharField("Lavozimi", max_length=150, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Kim tomonidan yaratilgan",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="created_users",
    )
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    def get_full_name_with_middle(self):
        parts = [self.last_name, self.first_name, self.middle_name]
        return " ".join(p for p in parts if p) or self.username

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def is_teacher_role(self):
        return self.role == self.Role.TEACHER

    @property
    def is_parent_role(self):
        return self.role == self.Role.PARENT


class TelegramLoginToken(models.Model):
    """
    Telegram bot orqali saytga xavfsiz kirish uchun bir martalik token.
    Parol hech qachon Telegram orqali ochiq matn sifatida yuborilmaydi —
    buning o'rniga vaqtinchalik (10 daqiqa amal qiladigan), bir marta
    ishlatiladigan havola yaratiladi (OWASP tavsiyalariga mos xavfsiz yechim).
    """

    token = models.CharField(max_length=64, unique=True, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="telegram_login_tokens"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Telegram login tokeni"
        verbose_name_plural = "Telegram login tokenlari"

    def __str__(self):
        return f"{self.user} — {self.token[:8]}..."

    def is_valid(self):
        from django.utils import timezone
        from datetime import timedelta
        if self.is_used:
            return False
        return timezone.now() - self.created_at < timedelta(minutes=10)
