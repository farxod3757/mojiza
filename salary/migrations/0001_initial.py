import django.core.validators
import django.db.models.deletion
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models

import salary.models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="SalaryRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("month", models.CharField(help_text="Format: YYYY-MM, masalan 2026-07", max_length=7, validators=[salary.models.validate_month], verbose_name="Oy")),
                ("base_amount", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=12, verbose_name="Asosiy oylik")),
                ("bonus", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=12, verbose_name="Bonus")),
                ("penalty", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=12, verbose_name="Jarima")),
                ("note", models.TextField(blank=True, verbose_name="Izoh")),
                ("is_paid", models.BooleanField(default=False, verbose_name="To'langan")),
                ("paid_at", models.DateTimeField(blank=True, null=True, verbose_name="To'langan sana")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan sana")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Yangilangan sana")),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_salary_records", to=settings.AUTH_USER_MODEL, verbose_name="Kim belgiladi")),
                ("teacher", models.ForeignKey(limit_choices_to={"role": "teacher"}, on_delete=django.db.models.deletion.CASCADE, related_name="salary_records", to=settings.AUTH_USER_MODEL, verbose_name="Tarbiyachi")),
                ("updated_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="updated_salary_records", to=settings.AUTH_USER_MODEL, verbose_name="Kim oxirgi yangiladi")),
            ],
            options={
                "verbose_name": "Oylik yozuvi",
                "verbose_name_plural": "Oylik yozuvlari",
                "ordering": ["-month", "teacher__last_name"],
                "unique_together": {("teacher", "month")},
            },
        ),
    ]
