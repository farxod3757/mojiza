from django.urls import path
from . import views

app_name = "news"

urlpatterns = [
    path("", views.news_list, name="news_list"),
    path("admin/", views.admin_news_list, name="admin_news_list"),
    path("admin/create/", views.admin_news_create, name="admin_news_create"),
    path("admin/<int:pk>/edit/", views.admin_news_update, name="admin_news_update"),
    path("admin/<int:pk>/delete/", views.admin_news_delete, name="admin_news_delete"),
]
