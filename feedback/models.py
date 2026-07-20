from django.conf import settings
from django.db import models


class Feedback(models.Model):
    """Ota-onadan kelgan fikr, taklif yoki murojaat."""

    class Kind(models.TextChoices):
        FEEDBACK = "feedback", "Fikr"
        SUGGESTION = "suggestion", "Taklif"
        COMPLAINT = "complaint", "Murojaat"

    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Ota-ona",
        on_delete=models.CASCADE, related_name="feedbacks",
        limit_choices_to={"role": "parent"},
    )
    kind = models.CharField("Turi", max_length=12, choices=Kind.choices, default=Kind.FEEDBACK)
    subject = models.CharField("Mavzu", max_length=200)
    message = models.TextField("Xabar matni")

    admin_reply = models.TextField("Administrator javobi", blank=True)
    replied_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim javob berdi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="replied_feedbacks",
    )
    replied_at = models.DateTimeField("Javob berilgan sana", null=True, blank=True)
    is_replied = models.BooleanField("Javob berilgan", default=False)

    created_at = models.DateTimeField("Yuborilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Fikr-mulohaza"
        verbose_name_plural = "Fikr-mulohazalar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_kind_display()} — {self.subject}"
