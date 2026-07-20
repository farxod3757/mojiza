from decimal import Decimal

from django.conf import settings
from django.db import models


class PaymentSettings(models.Model):
    """
    Bitta qatorli (singleton) sozlama: Administrator belgilaydigan
    standart oylik to'lov narxi. Har bir Invoice yaratilganda shu
    qiymat boshlang'ich summa sifatida taklif qilinadi (keyin har bir
    bola uchun alohida o'zgartirilishi mumkin).
    """

    default_monthly_amount = models.DecimalField(
        "Standart oylik to'lov summasi", max_digits=12, decimal_places=2, default=Decimal("0")
    )
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "To'lov sozlamasi"
        verbose_name_plural = "To'lov sozlamalari"

    def __str__(self):
        return f"Standart oylik to'lov: {self.default_monthly_amount} so'm"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Invoice(models.Model):
    """Bir bolaning bir oylik to'lov hisobi (bo'lib-bo'lib to'lash mumkin)."""

    child = models.ForeignKey(
        "children.Child", verbose_name="Bola", on_delete=models.CASCADE, related_name="invoices"
    )
    month = models.CharField("Oy", max_length=7, help_text="Format: YYYY-MM, masalan 2026-07")
    total_amount = models.DecimalField("Umumiy summa", max_digits=12, decimal_places=2)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim yaratdi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="created_invoices",
    )
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "To'lov hisobi"
        verbose_name_plural = "To'lov hisoblari"
        unique_together = ("child", "month")
        ordering = ["-month"]

    def __str__(self):
        return f"{self.child} — {self.month}"

    @property
    def paid_amount(self):
        return self.transactions.aggregate(s=models.Sum("amount"))["s"] or Decimal("0")

    @property
    def remaining_amount(self):
        remaining = self.total_amount - self.paid_amount
        return remaining if remaining > 0 else Decimal("0")

    @property
    def paid_percent(self):
        if not self.total_amount:
            return 0
        pct = (self.paid_amount / self.total_amount) * 100
        return min(round(pct), 100)

    @property
    def status(self):
        if self.paid_amount >= self.total_amount and self.total_amount > 0:
            return "full"
        if self.paid_amount > 0:
            return "partial"
        return "unpaid"

    @property
    def status_display(self):
        return {
            "full": "To'liq to'landi",
            "partial": "Qisman to'landi",
            "unpaid": "To'lanmagan",
        }[self.status]


class PaymentTransaction(models.Model):
    """Bitta to'lov hisobiga qilingan har bir to'lov (bo'lib-bo'lib to'lash)."""

    invoice = models.ForeignKey(
        Invoice, verbose_name="To'lov hisobi", on_delete=models.CASCADE, related_name="transactions"
    )
    amount = models.DecimalField("Summasi", max_digits=12, decimal_places=2)
    paid_at = models.DateTimeField("To'langan sana", auto_now_add=True)
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim qabul qildi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="received_payments",
    )
    note = models.CharField("Izoh", max_length=255, blank=True)

    class Meta:
        verbose_name = "To'lov"
        verbose_name_plural = "To'lovlar"
        ordering = ["-paid_at"]

    def __str__(self):
        return f"{self.invoice} — {self.amount}"
