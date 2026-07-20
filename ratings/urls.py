from django.urls import path
from . import views

app_name = "ratings"

urlpatterns = [
    path("rate/<int:teacher_pk>/", views.parent_rate_teacher, name="parent_rate_teacher"),
    path("admin/", views.admin_ratings_dashboard, name="admin_ratings_dashboard"),
]
