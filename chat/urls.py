from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    path("", views.inbox, name="inbox"),
    path("with-teacher/<int:teacher_id>/", views.open_with_teacher, name="open_with_teacher"),
    path("with-parent/<int:parent_id>/", views.open_with_parent, name="open_with_parent"),
    path("with-admin/", views.open_admin_thread, name="open_admin_thread"),
    path("admin/with-teacher/<int:teacher_id>/", views.admin_open_with_teacher, name="admin_open_with_teacher"),
    path("<int:pk>/", views.thread, name="thread"),
    path("<int:pk>/poll/", views.poll_new_messages, name="poll"),
]
