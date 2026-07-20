from django.urls import path
from . import views

app_name = "salary"

urlpatterns = [
    path("my/", views.teacher_my_salary, name="teacher_my_salary"),

    path("admin/", views.admin_salary_list, name="admin_salary_list"),
    path("admin/report/", views.admin_salary_report, name="admin_salary_report"),
    path("admin/<int:teacher_id>/<str:month>/", views.admin_salary_set, name="admin_salary_set"),
    path("admin/record/<int:pk>/toggle-paid/", views.admin_mark_paid, name="admin_mark_paid"),
]
