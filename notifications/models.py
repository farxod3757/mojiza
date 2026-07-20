from django.conf import settings
from django.db import models


class Notification(models.Model):
    """Administrator tomonidan ota-ona yoki tarbiyachiga yuborilgan bildirishnoma/yangilik."""

    class Kind(models.TextChoices):
        ADMIN = "admin", "Administratordan"
        TEACHER = "teacher", "Tarbiyachidan"
        SYSTEM = "system", "Tizim xabari"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Qabul qiluvchi",
        on_delete=models.CASCADE, related_name="notifications",
        limit_choices_to=models.Q(role="parent") | models.Q(role="teacher"),
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Yuboruvchi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="sent_notifications",
    )
    kind = models.CharField("Turi", max_length=10, choices=Kind.choices, default=Kind.SYSTEM)
    title = models.CharField("Sarlavha", max_length=200)
    message = models.TextField("Xabar matni")
    is_read = models.BooleanField("O'qilgan", default=False)
    created_at = models.DateTimeField("Yuborilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Bildirishnoma"
        verbose_name_plural = "Bildirishnomalar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.recipient} — {self.title}"
