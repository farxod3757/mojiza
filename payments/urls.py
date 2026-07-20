from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    path("", views.parent_invoice_list, name="parent_invoice_list"),
    path("admin/", views.admin_invoice_list, name="admin_invoice_list"),
    path("admin/create/", views.admin_invoice_create, name="admin_invoice_create"),
    path("admin/<int:pk>/", views.admin_invoice_detail, name="admin_invoice_detail"),
    path("admin/settings/", views.admin_payment_settings, name="admin_payment_settings"),
]
