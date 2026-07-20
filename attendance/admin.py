from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("child", "date", "status", "marked_by")
    list_filter = ("status", "date")
    search_fields = ("child__first_name", "child__last_name")
    date_hierarchy = "date"
    list_editable = ("status",)
