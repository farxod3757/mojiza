import logging
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from accounts.mixins import role_required
from accounts.models import User
from notifications.telegram import send_telegram_message
from .forms import FeedbackCreateForm, FeedbackReplyForm
from .models import Feedback

logger = logging.getLogger("mojiza")


@role_required(User.Role.PARENT)
def parent_feedback(request):
    """Ota-ona fikr/taklif/murojaat yuborishi va o'z yozganlarini ko'rishi."""
    if request.method == "POST":
        form = FeedbackCreateForm(request.POST)
        if form.is_valid():
            fb = form.save(commit=False)
            fb.parent = request.user
            fb.save()
            logger.info("Yangi murojaat: %s (%s)", request.user.username, fb.kind)
            messages.success(request, "Xabaringiz yuborildi! Administrator tez orada javob beradi.")
            return redirect("feedback:parent_feedback")
    else:
        form = FeedbackCreateForm()

    items = Feedback.objects.filter(parent=request.user)
    return render(request, "feedback/parent_feedback.html", {
        "form": form, "items": items, "active_menu": "feedback",
    })


@role_required(User.Role.ADMIN)
def admin_feedback_list(request):
    """Administrator uchun barcha murojaatlar ro'yxati."""
    items = Feedback.objects.select_related("parent").all()
    kind = request.GET.get("kind")
    status = request.GET.get("status")
    if kind:
        items = items.filter(kind=kind)
    if status == "replied":
        items = items.filter(is_replied=True)
    elif status == "pending":
        items = items.filter(is_replied=False)

    return render(request, "feedback/admin_feedback_list.html", {
        "items": items, "active_menu": "feedback",
        "kind_choices": Feedback.Kind.choices,
    })


@role_required(User.Role.ADMIN)
def admin_feedback_reply(request, pk):
    """Administrator ota-onaning murojaatiga javob yozadi."""
    fb = get_object_or_404(Feedback, pk=pk)
    if request.method == "POST":
        form = FeedbackReplyForm(request.POST, instance=fb)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.is_replied = True
            reply.replied_by = request.user
            reply.replied_at = timezone.now()
            reply.save()
            logger.info("Murojaatga javob berildi: %s -> %s", request.user.username, fb.parent)
            if fb.parent.telegram_id:
                send_telegram_message(
                    fb.parent.telegram_id,
                    f"✉️ <b>Administrator javobi</b>\nMavzu: {fb.subject}\n\n{reply.admin_reply}",
                )
            messages.success(request, "Javob yuborildi!")
            return redirect("feedback:admin_feedback_list")
    else:
        form = FeedbackReplyForm(instance=fb)
    return render(request, "feedback/admin_feedback_reply.html", {
        "form": form, "fb": fb, "active_menu": "feedback",
    })
