import logging

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST, require_GET

from accounts.models import User

from .forms import MessageForm
from .models import Conversation, Message
from .services import (
    teachers_for_parent, parents_for_teacher, parent_can_message_teacher,
    get_or_create_parent_teacher_conversation, get_or_create_teacher_admin_conversation,
    conversations_for_user,
)

logger = logging.getLogger("mojiza")


def _conversation_or_403(user, pk):
    conversation = get_object_or_404(Conversation, pk=pk)
    if not conversation.is_participant(user):
        raise PermissionDenied("Sizda ushbu suhbatga kirish huquqi mavjud emas.")
    return conversation


@login_required
def inbox(request):
    """Rolga qarab suhbatlar ro'yxati: ota-ona, tarbiyachi yoki administrator."""
    user = request.user
    conversations = list(
        conversations_for_user(user).select_related("parent", "teacher").prefetch_related("messages")
    )
    conversations.sort(key=lambda c: c.updated_at, reverse=True)

    rows = [
        {
            "conversation": c,
            "other": c.other_party_display(user),
            "last_message": c.last_message(),
            "unread": c.unread_count_for(user),
        }
        for c in conversations
    ]

    context = {"rows": rows, "active_menu": "chat"}

    if user.role == User.Role.PARENT:
        context["available_teachers"] = teachers_for_parent(user).exclude(
            id__in=[c.teacher_id for c in conversations]
        )
    elif user.role == User.Role.TEACHER:
        context["available_parents"] = parents_for_teacher(user).exclude(
            id__in=[c.parent_id for c in conversations if c.kind == Conversation.Kind.PARENT_TEACHER]
        )
        context["has_admin_thread"] = any(c.kind == Conversation.Kind.TEACHER_ADMIN for c in conversations)
    elif user.role == User.Role.ADMIN:
        context["teachers_without_thread"] = User.objects.filter(role=User.Role.TEACHER).exclude(
            id__in=[c.teacher_id for c in conversations]
        )

    return render(request, "chat/inbox.html", context)


@login_required
def open_with_teacher(request, teacher_id):
    """Ota-ona: biriktirilgan tarbiyachi bilan suhbatni ochadi (yoki yaratadi)."""
    if request.user.role != User.Role.PARENT:
        raise PermissionDenied("Faqat ota-onalar uchun.")
    teacher = get_object_or_404(User, id=teacher_id, role=User.Role.TEACHER)
    if not parent_can_message_teacher(request.user, teacher):
        raise PermissionDenied("Bu tarbiyachi sizning farzandingizga biriktirilmagan.")
    conversation = get_or_create_parent_teacher_conversation(request.user, teacher)
    return redirect("chat:thread", pk=conversation.pk)


@login_required
def open_with_parent(request, parent_id):
    """Tarbiyachi: o'z guruhidagi bola ota-onasi bilan suhbatni ochadi (yoki yaratadi)."""
    if request.user.role != User.Role.TEACHER:
        raise PermissionDenied("Faqat tarbiyachilar uchun.")
    parent = get_object_or_404(User, id=parent_id, role=User.Role.PARENT)
    if not parents_for_teacher(request.user).filter(id=parent.id).exists():
        raise PermissionDenied("Bu ota-onaning farzandi sizga biriktirilmagan.")
    conversation = get_or_create_parent_teacher_conversation(parent, request.user)
    return redirect("chat:thread", pk=conversation.pk)


@login_required
def open_admin_thread(request):
    """Tarbiyachi: administratsiya bilan suhbatni ochadi (yoki yaratadi)."""
    if request.user.role != User.Role.TEACHER:
        raise PermissionDenied("Faqat tarbiyachilar uchun.")
    conversation = get_or_create_teacher_admin_conversation(request.user)
    return redirect("chat:thread", pk=conversation.pk)


@login_required
def admin_open_with_teacher(request, teacher_id):
    """Administrator: muayyan tarbiyachi bilan suhbatni ochadi (yoki yaratadi)."""
    if request.user.role != User.Role.ADMIN:
        raise PermissionDenied("Faqat administrator uchun.")
    teacher = get_object_or_404(User, id=teacher_id, role=User.Role.TEACHER)
    conversation = get_or_create_teacher_admin_conversation(teacher)
    return redirect("chat:thread", pk=conversation.pk)


@login_required
def thread(request, pk):
    conversation = _conversation_or_403(request.user, pk)

    if request.method == "POST":
        form = MessageForm(request.POST, request.FILES)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.conversation = conversation
            msg.sender = request.user
            msg.save()
            conversation.save(update_fields=["updated_at"])
            logger.info("Chat xabari: %s -> conversation #%s", request.user.username, conversation.pk)
            _notify_telegram(conversation, msg)
            return redirect("chat:thread", pk=conversation.pk)
    else:
        form = MessageForm()

    # Suhbatdoshning xabarlarini o'qilgan deb belgilash
    Message.objects.filter(conversation=conversation, is_read=False).exclude(
        sender=request.user
    ).update(is_read=True, read_at=timezone.now())

    msgs = conversation.messages.select_related("sender").all()
    return render(request, "chat/thread.html", {
        "conversation": conversation,
        "messages_list": msgs,
        "form": form,
        "other": conversation.other_party_display(request.user),
        "active_menu": "chat",
        "last_id": msgs.last().id if msgs else 0,
    })


@login_required
@require_GET
def poll_new_messages(request, pk):
    """Suhbatga yangi xabarlarni AJAX orqali (real-vaqt effekti uchun) qaytaradi."""
    conversation = _conversation_or_403(request.user, pk)
    after_id = int(request.GET.get("after", 0) or 0)
    new_messages = conversation.messages.select_related("sender").filter(id__gt=after_id)

    if new_messages.exists():
        Message.objects.filter(
            conversation=conversation, id__gt=after_id, is_read=False
        ).exclude(sender=request.user).update(is_read=True, read_at=timezone.now())

    html = render_to_string("chat/_messages.html", {
        "messages_list": new_messages, "request": request,
    })
    return JsonResponse({
        "html": html,
        "last_id": new_messages.last().id if new_messages else after_id,
        "count": new_messages.count(),
    })


def _notify_telegram(conversation, message):
    """
    Suhbatdagi yangi xabar haqida qarshi tomonga Telegram orqali push
    yuboradi (2.2-band: 'Ikki tizim to'liq sinxron ishlasin').
    Administrator hisoblari botga ulanmaydi (xavfsizlik siyosati — 2.1-band),
    shuning uchun tarbiyachidan adminga yozilgan xabarlar uchun push
    jo'natilmaydi, faqat admin -> tarbiyachi va ota-ona <-> tarbiyachi
    yo'nalishlarida ishlaydi.
    """
    try:
        recipient = None
        if conversation.kind == Conversation.Kind.TEACHER_ADMIN:
            if message.sender.role == User.Role.ADMIN:
                recipient = conversation.teacher
        else:
            recipient = conversation.teacher if message.sender_id == conversation.parent_id else conversation.parent

        if not recipient or not recipient.telegram_id:
            return

        from notifications.telegram import send_telegram_message
        preview = message.text or "📎 Fayl yuborildi"
        sender_name = message.sender.get_full_name_with_middle()
        send_telegram_message(recipient.telegram_id, f"💬 <b>{sender_name}</b>\n{preview}")
    except Exception:  # noqa: BLE001 — chat asosiy oqimini bot xatosi buzmasin
        logger.exception("Telegram bildirishnoma yuborishda xatolik (chat)")
