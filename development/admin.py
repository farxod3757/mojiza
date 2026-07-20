from django.contrib import admin
from .models import ChildDevelopment


@admin.register(ChildDevelopment)
class ChildDevelopmentAdmin(admin.ModelAdmin):
    list_display = ("child", "speech", "logical_thinking", "physical_activity", "creativity", "communication", "updated_at")
    search_fields = ("child__first_name", "child__last_name")
