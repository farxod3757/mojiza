from django.urls import path
from . import views

app_name = "feedback"

urlpatterns = [
    path("", views.parent_feedback, name="parent_feedback"),
    path("admin/", views.admin_feedback_list, name="admin_feedback_list"),
    path("admin/<int:pk>/reply/", views.admin_feedback_reply, name="admin_feedback_reply"),
]
