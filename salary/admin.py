from django.contrib import admin

from .models import SalaryRecord


@admin.register(SalaryRecord)
class SalaryRecordAdmin(admin.ModelAdmin):
    list_display = ("teacher", "month", "base_amount", "bonus", "penalty", "is_paid")
    list_filter = ("month", "is_paid")
    search_fields = ("teacher__username", "teacher__first_name", "teacher__last_name")
    readonly_fields = ("created_at", "updated_at")
