from django.urls import path
from . import views

app_name = "groups"

urlpatterns = [
    path("", views.group_list, name="group_list"),
    path("create/", views.group_create, name="group_create"),
    path("<int:pk>/", views.group_detail, name="group_detail"),
    path("<int:pk>/edit/", views.group_update, name="group_update"),
    path("<int:pk>/delete/", views.group_delete, name="group_delete"),
]
