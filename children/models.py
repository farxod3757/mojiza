from django.conf import settings
from django.db import models


class Child(models.Model):
    """Bog'chaga qatnaydigan bola profili."""

    class Gender(models.TextChoices):
        MALE = "male", "O'g'il bola"
        FEMALE = "female", "Qiz bola"

    first_name = models.CharField("Ism", max_length=100)
    last_name = models.CharField("Familiya", max_length=100)
    middle_name = models.CharField("Sharif (otasining ismi)", max_length=100, blank=True)
    birth_date = models.DateField("Tug'ilgan sana")
    gender = models.CharField("Jinsi", max_length=10, choices=Gender.choices)
    photo = models.ImageField("Rasmi", upload_to="children_photos/", null=True, blank=True)

    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Ota-onasi",
        on_delete=models.CASCADE,
        related_name="children",
        limit_choices_to={"role": "parent"},
    )
    group = models.ForeignKey(
        "groups.Group",
        verbose_name="Guruhi",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="children",
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Tarbiyachisi",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="assigned_children",
        limit_choices_to={"role": "teacher"},
    )

    enrollment_date = models.DateField("Bog'chaga qabul qilingan sana")
    is_active = models.BooleanField("Faol", default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Kim tomonidan qo'shilgan",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="created_children",
    )
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)
    updated_at = models.DateTimeField("Yangilangan sana", auto_now=True)

    class Meta:
        verbose_name = "Bola"
        verbose_name_plural = "Bolalar"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        parts = [self.last_name, self.first_name, self.middle_name]
        return " ".join(p for p in parts if p)

    @property
    def age(self):
        from datetime import date
        today = date.today()
        return today.year - self.birth_date.year - (
            (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
        )
