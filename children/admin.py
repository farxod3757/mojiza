from django.contrib import admin
from .models import Child


@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    list_display = ("full_name", "gender", "birth_date", "parent", "group", "teacher", "is_active")
    list_filter = ("gender", "is_active", "group")
    search_fields = ("first_name", "last_name", "middle_name")
