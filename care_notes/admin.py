from django.contrib import admin
from .models import TeacherNote


@admin.register(TeacherNote)
class TeacherNoteAdmin(admin.ModelAdmin):
    list_display = ("child", "teacher", "date", "text")
    list_filter = ("date",)
    search_fields = ("child__first_name", "child__last_name", "text")
    date_hierarchy = "date"


from .models import DailyActivity


@admin.register(DailyActivity)
class DailyActivityAdmin(admin.ModelAdmin):
    list_display = ("group", "title", "date", "teacher")
    list_filter = ("group", "date")
    search_fields = ("title", "description")
    date_hierarchy = "date"
