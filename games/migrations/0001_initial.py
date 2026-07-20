import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ParentGameStats",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("total_points", models.PositiveIntegerField(default=0, verbose_name="Jami ball")),
                ("games_played", models.PositiveIntegerField(default=0, verbose_name="O'yinlar soni")),
                ("best_score", models.PositiveIntegerField(default=0, verbose_name="Eng yuqori natija")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Yangilangan sana")),
                ("parent", models.OneToOneField(limit_choices_to={"role": "parent"}, on_delete=django.db.models.deletion.CASCADE, related_name="game_stats", to=settings.AUTH_USER_MODEL, verbose_name="Ota-ona")),
            ],
            options={
                "verbose_name": "O'yin statistikasi",
                "verbose_name_plural": "O'yin statistikalari",
            },
        ),
        migrations.CreateModel(
            name="GameSession",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("game_type", models.CharField(choices=[("memory", "Xotira o'yini"), ("sequence", "Ketma-ketlik o'yini")], max_length=10, verbose_name="O'yin turi")),
                ("points_earned", models.PositiveIntegerField(default=0, verbose_name="Olingan ball")),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="O'ynalgan vaqti")),
                ("parent", models.ForeignKey(limit_choices_to={"role": "parent"}, on_delete=django.db.models.deletion.CASCADE, related_name="game_sessions", to=settings.AUTH_USER_MODEL, verbose_name="Ota-ona")),
            ],
            options={
                "verbose_name": "O'yin natijasi",
                "verbose_name_plural": "O'yin natijalari",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="DiscountHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("percent", models.PositiveSmallIntegerField(verbose_name="Chegirma foizi")),
                ("points_at_time", models.PositiveIntegerField(verbose_name="Shu paytdagi ball")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Sana")),
                ("parent", models.ForeignKey(limit_choices_to={"role": "parent"}, on_delete=django.db.models.deletion.CASCADE, related_name="discount_history", to=settings.AUTH_USER_MODEL, verbose_name="Ota-ona")),
            ],
            options={
                "verbose_name": "Chegirma tarixi",
                "verbose_name_plural": "Chegirmalar tarixi",
                "ordering": ["-created_at"],
            },
        ),
    ]
