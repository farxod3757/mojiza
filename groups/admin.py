from django.contrib import admin
from .models import Group


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "age_range_display", "teacher", "max_children", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "code")
