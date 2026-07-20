from django.urls import path
from . import views

app_name = "teacher_portal"

urlpatterns = [
    path("", views.my_group, name="my_group"),
    path("child/<int:pk>/", views.child_detail, name="child_detail"),
    path("child/<int:pk>/add-note/", views.add_note, name="add_note"),
    path("child/<int:pk>/development/", views.update_development, name="update_development"),
    path("attendance/", views.attendance_sheet, name="attendance_sheet"),
    path("gallery/", views.gallery_upload, name="gallery_upload"),
    path("activities/", views.daily_activities, name="daily_activities"),
]
