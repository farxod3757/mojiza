import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import chat.models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Conversation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kind", models.CharField(choices=[("parent_teacher", "Ota-ona ↔ Tarbiyachi"), ("teacher_admin", "Tarbiyachi ↔ Administrator")], max_length=20, verbose_name="Turi")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan sana")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Oxirgi faollik")),
                ("parent", models.ForeignKey(blank=True, limit_choices_to={"role": "parent"}, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="parent_conversations", to=settings.AUTH_USER_MODEL, verbose_name="Ota-ona")),
                ("teacher", models.ForeignKey(blank=True, limit_choices_to={"role": "teacher"}, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="teacher_conversations", to=settings.AUTH_USER_MODEL, verbose_name="Tarbiyachi")),
            ],
            options={
                "verbose_name": "Suhbat",
                "verbose_name_plural": "Suhbatlar",
                "ordering": ["-updated_at"],
            },
        ),
        migrations.CreateModel(
            name="Message",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField(blank=True, verbose_name="Matn")),
                ("attachment", models.FileField(blank=True, null=True, upload_to=chat.models.chat_attachment_path, verbose_name="Fayl / rasm")),
                ("is_read", models.BooleanField(default=False, verbose_name="O'qilgan")),
                ("read_at", models.DateTimeField(blank=True, null=True, verbose_name="O'qilgan vaqti")),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Yuborilgan vaqti")),
                ("conversation", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="messages", to="chat.conversation", verbose_name="Suhbat")),
                ("sender", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="sent_chat_messages", to=settings.AUTH_USER_MODEL, verbose_name="Yuboruvchi")),
            ],
            options={
                "verbose_name": "Xabar",
                "verbose_name_plural": "Xabarlar",
                "ordering": ["created_at"],
            },
        ),
        migrations.AddConstraint(
            model_name="conversation",
            constraint=models.UniqueConstraint(condition=models.Q(("kind", "parent_teacher")), fields=("kind", "parent", "teacher"), name="unique_parent_teacher_conversation"),
        ),
        migrations.AddConstraint(
            model_name="conversation",
            constraint=models.UniqueConstraint(condition=models.Q(("kind", "teacher_admin")), fields=("kind", "teacher"), name="unique_teacher_admin_conversation"),
        ),
    ]
