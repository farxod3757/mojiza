"""
Ota-ona ↔ Tarbiyachi va Tarbiyachi ↔ Admin suhbatlari uchun ruxsat va
yordamchi funksiyalar. Barcha chat view'lari xavfsizlik tekshiruvi uchun
shu modulga tayanadi — "faqat biriktirilgan foydalanuvchilar yozisha oladi"
talabi shu yerda amalga oshiriladi.
"""
from django.db.models import Q

from accounts.models import User
from children.models import Child


def teachers_for_parent(parent):
    """Ota-onaning farzandlariga biriktirilgan barcha (unikal) tarbiyachilar."""
    teacher_ids = set()
    children = Child.objects.filter(parent=parent, is_active=True).select_related("teacher", "group__teacher")
    for child in children:
        if child.teacher_id:
            teacher_ids.add(child.teacher_id)
        elif child.group_id and child.group.teacher_id:
            teacher_ids.add(child.group.teacher_id)
    return User.objects.filter(id__in=teacher_ids, role=User.Role.TEACHER)


def parents_for_teacher(teacher):
    """Tarbiyachiga (bevosita yoki guruhi orqali) biriktirilgan bolalarning ota-onalari."""
    children = Child.objects.filter(
        Q(teacher=teacher) | Q(group__teacher=teacher), is_active=True
    ).select_related("parent")
    parent_ids = {c.parent_id for c in children if c.parent_id}
    return User.objects.filter(id__in=parent_ids, role=User.Role.PARENT)


def parent_can_message_teacher(parent, teacher):
    return teachers_for_parent(parent).filter(id=teacher.id).exists()


def get_or_create_parent_teacher_conversation(parent, teacher):
    from .models import Conversation
    conversation, _ = Conversation.objects.get_or_create(
        kind=Conversation.Kind.PARENT_TEACHER, parent=parent, teacher=teacher,
    )
    return conversation


def get_or_create_teacher_admin_conversation(teacher):
    from .models import Conversation
    conversation, _ = Conversation.objects.get_or_create(
        kind=Conversation.Kind.TEACHER_ADMIN, teacher=teacher,
    )
    return conversation


def conversations_for_user(user):
    from .models import Conversation
    if user.role == User.Role.PARENT:
        return Conversation.objects.filter(parent=user, kind=Conversation.Kind.PARENT_TEACHER)
    if user.role == User.Role.TEACHER:
        return Conversation.objects.filter(
            Q(teacher=user, kind=Conversation.Kind.PARENT_TEACHER)
            | Q(teacher=user, kind=Conversation.Kind.TEACHER_ADMIN)
        )
    if user.role == User.Role.ADMIN:
        return Conversation.objects.filter(kind=Conversation.Kind.TEACHER_ADMIN)
    return Conversation.objects.none()


def total_unread_for_user(user):
    if not getattr(user, "is_authenticated", False):
        return 0
    from .models import Message
    convos = conversations_for_user(user)
    return Message.objects.filter(conversation__in=convos, is_read=False).exclude(sender=user).count()
