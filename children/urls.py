from django.urls import path
from . import views

app_name = "children"

urlpatterns = [
    path("", views.child_list, name="child_list"),
    path("create/", views.child_create, name="child_create"),
    path("<int:pk>/", views.child_detail, name="child_detail"),
    path("<int:pk>/edit/", views.child_update, name="child_update"),
    path("<int:pk>/delete/", views.child_delete, name="child_delete"),

    # 3-bosqich: Ota-ona uchun
    path("mine/", views.parent_child_list, name="parent_child_list"),
    path("mine/<int:pk>/", views.parent_child_detail, name="parent_child_detail"),
]
