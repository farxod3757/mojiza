from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Group(models.Model):
    """Bog'cha guruhi (masalan: 'Quyoshcha', 'Kapalakcha')."""

    name = models.CharField("Guruh nomi", max_length=150)
    code = models.CharField("Guruh kodi", max_length=30, unique=True)
    min_age = models.PositiveSmallIntegerField("Yosh oralig'i (dan)")
    max_age = models.PositiveSmallIntegerField("Yosh oralig'i (gacha)")
    max_children = models.PositiveSmallIntegerField("Maksimal bola soni", default=20)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Tarbiyachi",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="assigned_groups",
        limit_choices_to={"role": "teacher"},
    )
    description = models.TextField("Tavsif", blank=True)
    is_active = models.BooleanField("Faol", default=True)
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "Guruh"
        verbose_name_plural = "Guruhlar"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def clean(self):
        if self.min_age is not None and self.max_age is not None and self.min_age > self.max_age:
            raise ValidationError("Yosh oralig'i noto'g'ri: 'dan' qiymati 'gacha'dan katta bo'lmasligi kerak.")

    @property
    def current_children_count(self):
        return self.children.count()

    @property
    def age_range_display(self):
        return f"{self.min_age}-{self.max_age} yosh"
