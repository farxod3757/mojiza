from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class ChildDevelopment(models.Model):
    """Bolaning rivojlanish ko'rsatkichlari (0-100 oralig'ida foiz sifatida)."""

    child = models.OneToOneField(
        "children.Child", verbose_name="Bola", on_delete=models.CASCADE, related_name="development"
    )
    speech = models.PositiveSmallIntegerField(
        "Nutqi", default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    logical_thinking = models.PositiveSmallIntegerField(
        "Mantiqiy fikrlashi", default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    physical_activity = models.PositiveSmallIntegerField(
        "Jismoniy faolligi", default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    creativity = models.PositiveSmallIntegerField(
        "Ijodkorligi", default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    communication = models.PositiveSmallIntegerField(
        "Muloqoti", default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    note = models.TextField("Qo'shimcha izoh", blank=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim yangiladi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="updated_developments",
    )
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "Bola rivojlanishi"
        verbose_name_plural = "Bolalar rivojlanishi"

    def __str__(self):
        return f"{self.child} — rivojlanish ko'rsatkichlari"

    @property
    def average(self):
        values = [self.speech, self.logical_thinking, self.physical_activity, self.creativity, self.communication]
        return round(sum(values) / len(values))

    @property
    def as_list(self):
        return [
            ("Nutqi", self.speech, "bi-chat-dots"),
            ("Mantiqiy fikrlashi", self.logical_thinking, "bi-puzzle"),
            ("Jismoniy faolligi", self.physical_activity, "bi-bicycle"),
            ("Ijodkorligi", self.creativity, "bi-palette"),
            ("Muloqoti", self.communication, "bi-people"),
        ]
