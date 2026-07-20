import os

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}


class Conversation(models.Model):
    """
    Ikki turdagi suhbatni ifodalaydi:
      - parent_teacher: bitta ota-ona va bitta tarbiyachi orasida (faqat
        ota-onaning farzandiga biriktirilgan tarbiyachi bilan).
      - teacher_admin: bitta tarbiyachi va administratorlar orasida
        (har qanday admin rolidagi foydalanuvchi javob bera oladi).
    """

    class Kind(models.TextChoices):
        PARENT_TEACHER = "parent_teacher", "Ota-ona ↔ Tarbiyachi"
        TEACHER_ADMIN = "teacher_admin", "Tarbiyachi ↔ Administrator"

    kind = models.CharField("Turi", max_length=20, choices=Kind.choices)

    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Ota-ona",
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name="parent_conversations",
        limit_choices_to={"role": "parent"},
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Tarbiyachi",
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name="teacher_conversations",
        limit_choices_to={"role": "teacher"},
    )

    created_at = models.DateTimeField("Yaratilgan sana", auto_now_add=True)
    updated_at = models.DateTimeField("Oxirgi faollik", auto_now=True)

    class Meta:
        verbose_name = "Suhbat"
        verbose_name_plural = "Suhbatlar"
        ordering = ["-updated_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["kind", "parent", "teacher"],
                name="unique_parent_teacher_conversation",
                condition=models.Q(kind="parent_teacher"),
            ),
            models.UniqueConstraint(
                fields=["kind", "teacher"],
                name="unique_teacher_admin_conversation",
                condition=models.Q(kind="teacher_admin"),
            ),
        ]

    def __str__(self):
        if self.kind == self.Kind.PARENT_TEACHER:
            return f"{self.parent} ↔ {self.teacher}"
        return f"{self.teacher} ↔ Administratorlar"

    def clean(self):
        if self.kind == self.Kind.PARENT_TEACHER and (not self.parent_id or not self.teacher_id):
            raise ValidationError("Ota-ona ↔ Tarbiyachi suhbati uchun ikkala tomon ham kerak.")
        if self.kind == self.Kind.TEACHER_ADMIN and not self.teacher_id:
            raise ValidationError("Tarbiyachi ↔ Administrator suhbati uchun tarbiyachi kerak.")

    def other_party_display(self, viewer):
        """Berilgan foydalanuvchi nuqtai nazaridan suhbatdoshning nomi."""
        if self.kind == self.Kind.TEACHER_ADMIN:
            if getattr(viewer, "role", None) == "admin":
                return self.teacher.get_full_name_with_middle() if self.teacher else "Tarbiyachi"
            return "Administratsiya"
        if getattr(viewer, "role", None) == "parent":
            return self.teacher.get_full_name_with_middle() if self.teacher else "Tarbiyachi"
        return self.parent.get_full_name_with_middle() if self.parent else "Ota-ona"

    def is_participant(self, user):
        if not getattr(user, "is_authenticated", False):
            return False
        if self.kind == self.Kind.TEACHER_ADMIN:
            return user.role == "admin" or self.teacher_id == user.id
        return self.parent_id == user.id or self.teacher_id == user.id

    def unread_count_for(self, user):
        return self.messages.filter(is_read=False).exclude(sender=user).count()

    def last_message(self):
        return self.messages.order_by("-created_at").first()


def chat_attachment_path(instance, filename):
    return f"chat_attachments/{instance.conversation_id}/{filename}"


class Message(models.Model):
    """Suhbatdagi bitta xabar — matn va/yoki fayl/rasm biriktirmasi bilan."""

    conversation = models.ForeignKey(
        Conversation, verbose_name="Suhbat", on_delete=models.CASCADE, related_name="messages",
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Yuboruvchi",
        on_delete=models.CASCADE, related_name="sent_chat_messages",
    )
    text = models.TextField("Matn", blank=True)
    attachment = models.FileField(
        "Fayl / rasm", upload_to=chat_attachment_path, null=True, blank=True,
    )
    is_read = models.BooleanField("O'qilgan", default=False)
    read_at = models.DateTimeField("O'qilgan vaqti", null=True, blank=True)
    created_at = models.DateTimeField("Yuborilgan vaqti", auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "Xabar"
        verbose_name_plural = "Xabarlar"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.sender} — {self.text[:30] if self.text else '[fayl]'}"

    def clean(self):
        if not self.text and not self.attachment:
            raise ValidationError("Xabar matni yoki biriktirma bo'lishi shart.")

    @property
    def is_image(self):
        if not self.attachment:
            return False
        ext = os.path.splitext(self.attachment.name)[1].lower()
        return ext in IMAGE_EXTENSIONS

    @property
    def filename(self):
        if not self.attachment:
            return ""
        return os.path.basename(self.attachment.name)
