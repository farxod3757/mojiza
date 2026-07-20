from django.conf import settings
from django.db import models


class Photo(models.Model):
    """Guruh faoliyati davomida olingan rasm. Administrator yoki Tarbiyachi yuklaydi."""

    group = models.ForeignKey(
        "groups.Group", verbose_name="Guruhi", on_delete=models.CASCADE, related_name="photos"
    )
    image = models.ImageField("Rasm", upload_to="gallery/photos/")
    caption = models.CharField("Tavsif", max_length=255, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim yukladi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_photos",
    )
    created_at = models.DateTimeField("Yuklangan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Rasm"
        verbose_name_plural = "Rasmlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.group} — {self.caption or self.id}"


class Video(models.Model):
    """Guruh faoliyati davomida olingan video. Administrator yoki Tarbiyachi yuklaydi."""

    group = models.ForeignKey(
        "groups.Group", verbose_name="Guruhi", on_delete=models.CASCADE, related_name="videos"
    )
    video_file = models.FileField("Video fayl", upload_to="gallery/videos/", null=True, blank=True)
    video_url = models.URLField("Video havolasi (ixtiyoriy)", blank=True)
    caption = models.CharField("Tavsif", max_length=255, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Kim yukladi",
        on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_videos",
    )
    created_at = models.DateTimeField("Yuklangan sana", auto_now_add=True)

    class Meta:
        verbose_name = "Video"
        verbose_name_plural = "Videolar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.group} — {self.caption or self.id}"
