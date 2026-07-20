from django.conf import settings
from django.db import models


class News(models.Model):
    """Administrator joylagan yangilik/e'lon — barcha foydalanuvchilarga ko'rinadi."""

    title = models.CharField("Sarlavha", max_length=200)
    content = models.TextField("Matn")
    cover_image = models.ImageField("Rasm (ixtiyoriy)", upload_to="news/", null=True, blank=True)
    is_published = models.BooleanField("Chop etilgan", default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim joyladi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="created_news",
    )
    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Yangilik"
        verbose_name_plural = "Yangiliklar"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
