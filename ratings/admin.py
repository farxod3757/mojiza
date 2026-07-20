from django.contrib import admin
from .models import TeacherRating


@admin.register(TeacherRating)
class TeacherRatingAdmin(admin.ModelAdmin):
    list_display = ("teacher", "parent", "stars", "month", "created_at")
    list_filter = ("month", "stars")
    search_fields = ("teacher__username", "parent__username")
