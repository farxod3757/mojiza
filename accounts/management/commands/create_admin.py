import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Environment o'zgaruvchilari orqali superuser yaratadi (agar mavjud bo'lmasa)"

    def handle(self, *args, **options):
        User = get_user_model()

        login = os.environ.get("DJANGO_SUPERUSER_LOGIN")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "")

        if not login or not password:
            self.stdout.write(self.style.WARNING(
                "DJANGO_SUPERUSER_LOGIN yoki DJANGO_SUPERUSER_PASSWORD topilmadi, o'tkazib yuborildi."
            ))
            return

        username_field = User.USERNAME_FIELD

        if User.objects.filter(**{username_field: login}).exists():
            self.stdout.write(self.style.WARNING(f"'{login}' allaqachon mavjud, yaratilmadi."))
            return

        extra_fields = {}
        if email and "email" in [f.name for f in User._meta.get_fields()]:
            extra_fields["email"] = email

        User.objects.create_superuser(
            **{username_field: login},
            password=password,
            **extra_fields,
        )
        self.stdout.write(self.style.SUCCESS(f"Superuser '{login}' muvaffaqiyatli yaratildi!"))