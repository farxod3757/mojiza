from django.contrib import admin
from .models import Photo, Video


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ("group", "caption", "uploaded_by", "created_at")
    list_filter = ("group",)
    search_fields = ("caption", "group__name")


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("group", "caption", "uploaded_by", "created_at")
    list_filter = ("group",)
    search_fields = ("caption", "group__name")
