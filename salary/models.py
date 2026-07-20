import re
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def validate_month(value):
    if not MONTH_RE.match(value or ""):
        raise ValidationError("Oy formati noto'g'ri. Kerakli format: YYYY-MM (masalan 2026-07).")


class SalaryRecord(models.Model):
    """Bitta tarbiyachining bitta oy uchun oylik/bonus/jarima/to'lov yozuvi."""

    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Tarbiyachi",
        on_delete=models.CASCADE, related_name="salary_records",
        limit_choices_to={"role": "teacher"},
    )
    month = models.CharField(
        "Oy", max_length=7, validators=[validate_month],
        help_text="Format: YYYY-MM, masalan 2026-07",
    )
    base_amount = models.DecimalField("Asosiy oylik", max_digits=12, decimal_places=2, default=Decimal("0"))
    bonus = models.DecimalField("Bonus", max_digits=12, decimal_places=2, default=Decimal("0"))
    penalty = models.DecimalField("Jarima", max_digits=12, decimal_places=2, default=Decimal("0"))
    note = models.TextField("Izoh", blank=True)

    is_paid = models.BooleanField("To'langan", default=False)
    paid_at = models.DateTimeField("To'langan sana", null=True, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim belgiladi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="created_salary_records",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim oxirgi yangiladi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="updated_salary_records",
    )
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "Oylik yozuvi"
        verbose_name_plural = "Oylik yozuvlari"
        unique_together = ("teacher", "month")
        ordering = ["-month", "teacher__last_name"]

    def __str__(self):
        return f"{self.teacher} — {self.month}"

    @property
    def total_amount(self):
        return self.base_amount + self.bonus - self.penalty

    @property
    def status_display(self):
        return "To'langan" if self.is_paid else "To'lanmagan"
