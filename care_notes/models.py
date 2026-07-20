from django.conf import settings
from django.db import models
from django.utils import timezone


class TeacherNote(models.Model):
    """Tarbiyachining bola haqidagi kundalik izohi (masalan: 'Bugun yaxshi qatnashdi')."""

    child = models.ForeignKey(
        "children.Child", verbose_name="Bola", on_delete=models.CASCADE, related_name="teacher_notes"
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Tarbiyachi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="written_notes",
        limit_choices_to={"role": "teacher"},
    )
    text = models.TextField("Izoh matni")
    date = models.DateField("Sana", default=timezone.now)
    created_at = models.DateTimeField("Yozilgan vaqt", auto_now_add=True)

    class Meta:
        verbose_name = "Tarbiyachi izohi"
        verbose_name_plural = "Tarbiyachi izohlari"
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.child} — {self.date}"


class DailyActivity(models.Model):
    """
    Tarbiyachi tomonidan yoziladigan guruhning kunlik mashg'ulot rejasi/hisoboti
    (masalan: 'Rasm chizish darsi', 'Ertalabki gimnastika').
    """

    group = models.ForeignKey(
        "groups.Group", verbose_name="Guruh", on_delete=models.CASCADE, related_name="daily_activities"
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Tarbiyachi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="written_activities",
        limit_choices_to={"role": "teacher"},
    )
    title = models.CharField("Mashg'ulot nomi", max_length=200)
    description = models.TextField("Tavsif", blank=True)
    date = models.DateField("Sana", default=timezone.now)
    created_at = models.DateTimeField("Yozilgan vaqt", auto_now_add=True)

    class Meta:
        verbose_name = "Kunlik mashg'ulot"
        verbose_name_plural = "Kunlik mashg'ulotlar"
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.group} — {self.title} ({self.date})"
