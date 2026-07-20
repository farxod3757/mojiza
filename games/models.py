from django.conf import settings
from django.db import models


def discount_for_points(points):
    """Ballarga qarab avtomatik chegirma foizi. Hech qachon 15% dan oshmaydi (3-bosqich talabi)."""
    if points >= 300:
        return 15
    if points >= 200:
        return 10
    if points >= 100:
        return 5
    return 0


class ParentGameStats(models.Model):
    """Har bir ota-onaning jami ball, o'yin soni va eng yuqori natijasi."""

    parent = models.OneToOneField(
        settings.AUTH_USER_MODEL, verbose_name="Ota-ona",
        on_delete=models.CASCADE, related_name="game_stats",
        limit_choices_to={"role": "parent"},
    )
    total_points = models.PositiveIntegerField("Jami ball", default=0)
    games_played = models.PositiveIntegerField("O'yinlar soni", default=0)
    best_score = models.PositiveIntegerField("Eng yuqori natija", default=0)
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "O'yin statistikasi"
        verbose_name_plural = "O'yin statistikalari"

    def __str__(self):
        return f"{self.parent} — {self.total_points} ball"

    @property
    def discount_percent(self):
        return discount_for_points(self.total_points)


class GameSession(models.Model):
    """Bitta o'ynalgan o'yin natijasi (tarix uchun)."""

    class GameType(models.TextChoices):
        MEMORY = "memory", "Xotira o'yini"
        SEQUENCE = "sequence", "Ketma-ketlik o'yini"

    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Ota-ona",
        on_delete=models.CASCADE, related_name="game_sessions",
        limit_choices_to={"role": "parent"},
    )
    game_type = models.CharField("O'yin turi", max_length=10, choices=GameType.choices)
    points_earned = models.PositiveIntegerField("Olingan ball", default=0)
    created_at = models.DateTimeField("O'ynalgan vaqti", auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "O'yin natijasi"
        verbose_name_plural = "O'yin natijalari"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.parent} — {self.get_game_type_display()} ({self.points_earned})"


class DiscountHistory(models.Model):
    """Chegirma darajasi o'zgargan har bir hodisa (3-bosqich: 'Chegirmalar tarixi saqlansin')."""

    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Ota-ona",
        on_delete=models.CASCADE, related_name="discount_history",
        limit_choices_to={"role": "parent"},
    )
    percent = models.PositiveSmallIntegerField("Chegirma foizi")
    points_at_time = models.PositiveIntegerField("Shu paytdagi ball")
    created_at = models.DateTimeField("Sana", auto_now_add=True)

    class Meta:
        verbose_name = "Chegirma tarixi"
        verbose_name_plural = "Chegirmalar tarixi"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.parent} — {self.percent}%"
