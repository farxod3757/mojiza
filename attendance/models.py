from django.conf import settings
from django.db import models


class Attendance(models.Model):
    """Bolaning kunlik davomat yozuvi. Faqat Administrator/Tarbiyachi belgilaydi, Ota-ona faqat ko'radi."""

    class Status(models.TextChoices):
        PRESENT = "present", "Kelgan"
        ABSENT = "absent", "Kelmagan"
        LATE = "late", "Kech qolgan"

    child = models.ForeignKey(
        "children.Child", verbose_name="Bola", on_delete=models.CASCADE, related_name="attendance_records"
    )
    date = models.DateField("Sana")
    status = models.CharField("Holati", max_length=10, choices=Status.choices, default=Status.PRESENT)
    note = models.CharField("Izoh", max_length=255, blank=True)
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim belgiladi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="marked_attendance",
    )
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Davomat"
        verbose_name_plural = "Davomat"
        unique_together = ("child", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.child} — {self.date} — {self.get_status_display()}"
