from django.contrib import admin
from .models import Feedback


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("parent", "kind", "subject", "is_replied", "created_at")
    list_filter = ("kind", "is_replied")
    search_fields = ("subject", "message", "parent__username")
