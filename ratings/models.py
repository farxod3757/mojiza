from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class TeacherRating(models.Model):
    """
    Ota-onaning tarbiyachiga oylik bahosi (1-5 yulduz + izoh).
    Har bir ota-ona bitta tarbiyachiga bir oyda faqat bitta baho bera oladi.
    """

    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Ota-ona",
        on_delete=models.CASCADE, related_name="given_ratings",
        limit_choices_to={"role": "parent"},
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Tarbiyachi",
        on_delete=models.CASCADE, related_name="received_ratings",
        limit_choices_to={"role": "teacher"},
    )
    child = models.ForeignKey(
        "children.Child", verbose_name="Bola", on_delete=models.CASCADE,
        related_name="teacher_ratings", null=True, blank=True,
    )
    stars = models.PositiveSmallIntegerField(
        "Yulduzlar (1-5)", validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField("Izoh", blank=True)
    month = models.CharField("Oy", max_length=7, help_text="Format: YYYY-MM")
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Tarbiyachi bahosi"
        verbose_name_plural = "Tarbiyachi baholari"
        unique_together = ("parent", "teacher", "month")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.teacher} — {self.stars}⭐ ({self.month})"
