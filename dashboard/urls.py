from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.dashboard_redirect, name="redirect"),

    path("admin/", views.admin_dashboard, name="admin_dashboard"),

    path("teacher/welcome/", views.teacher_welcome, name="teacher_welcome"),
    path("teacher/dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/profile/", views.teacher_profile, name="teacher_profile"),

    path("parent/welcome/", views.parent_welcome, name="parent_welcome"),
    path("parent/dashboard/", views.parent_dashboard, name="parent_dashboard"),
    path("parent/profile/", views.parent_profile, name="parent_profile"),

    path("change-password/", views.change_password, name="change_password"),
]
