from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "get_full_name", "role", "phone_number", "is_active", "created_at")
    list_filter = ("role", "is_active")
    search_fields = ("username", "first_name", "last_name", "phone_number", "email")
    fieldsets = UserAdmin.fieldsets + (
        ("Qo'shimcha ma'lumot", {"fields": ("role", "phone_number", "avatar", "created_by")}),
    )
    readonly_fields = ("created_by", "created_at", "updated_at")


from .models import TelegramLoginToken


@admin.register(TelegramLoginToken)
class TelegramLoginTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "token", "is_used", "created_at")
    readonly_fields = ("token", "created_at")
