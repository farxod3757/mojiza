from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.CustomLogoutView.as_view(), name="logout"),

    path("password-reset/", views.CustomPasswordResetView.as_view(), name="password_reset"),
    path("password-reset/done/", views.CustomPasswordResetDoneView.as_view(), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", views.CustomPasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("reset/done/", views.CustomPasswordResetCompleteView.as_view(), name="password_reset_complete"),

    path("users/", views.AdminUserListView.as_view(), name="user_list"),
    path("users/create/", views.admin_create_user, name="create_user"),

    # 2-bosqich: Ota-onalar
    path("parents/", views.parent_list, name="parent_list"),
    path("parents/create/", views.parent_create, name="parent_create"),
    path("parents/<int:pk>/", views.parent_detail, name="parent_detail"),
    path("parents/<int:pk>/edit/", views.parent_update, name="parent_update"),
    path("parents/<int:pk>/delete/", views.parent_delete, name="parent_delete"),

    # 2-bosqich: Tarbiyachilar
    path("teachers/", views.teacher_list, name="teacher_list"),
    path("teachers/create/", views.teacher_create, name="teacher_create"),
    path("teachers/<int:pk>/", views.teacher_detail, name="teacher_detail"),
    path("teachers/<int:pk>/edit/", views.teacher_update, name="teacher_update"),
    path("teachers/<int:pk>/delete/", views.teacher_delete, name="teacher_delete"),

    # 4-bosqich: Telegram bot orqali xavfsiz kirish
    path("telegram-login/<str:token>/", views.telegram_magic_login, name="telegram_magic_login"),
]
