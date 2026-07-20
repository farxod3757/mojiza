import logging

from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from accounts.mixins import role_required
from accounts.models import User
from .forms import BroadcastNotificationForm
from .models import Notification
from .telegram import push_notification

logger = logging.getLogger("mojiza")


@role_required(User.Role.PARENT, User.Role.TEACHER)
def notification_list(request):
    items = Notification.objects.filter(recipient=request.user)
    # Sahifaga kirilganda barcha ko'ringan xabarlar o'qilgan deb belgilanadi
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return render(request, "notifications/notification_list.html", {
        "items": items, "active_menu": "notifications",
    })


@role_required(User.Role.PARENT, User.Role.TEACHER)
@require_POST
def mark_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notif.is_read = True
    notif.save(update_fields=["is_read"])
    return redirect("notifications:notification_list")


@role_required(User.Role.ADMIN)
def admin_send_notification(request):
    """Administrator barcha ota-onalarga, barcha tarbiyachilarga yoki tanlangan guruh ota-onalariga xabar yuboradi."""
    if request.method == "POST":
        form = BroadcastNotificationForm(request.POST)
        if form.is_valid():
            scope = form.cleaned_data["scope"]
            title = form.cleaned_data["title"]
            message = form.cleaned_data["message"]

            if scope == BroadcastNotificationForm.SCOPE_GROUP:
                group = form.cleaned_data["group"]
                recipients = User.objects.filter(
                    role=User.Role.PARENT, children__group=group
                ).distinct()
            elif scope == BroadcastNotificationForm.SCOPE_ALL_TEACHERS:
                recipients = User.objects.filter(role=User.Role.TEACHER)
            else:
                recipients = User.objects.filter(role=User.Role.PARENT)

            notifications = [
                Notification(
                    recipient=recipient, sender=request.user, kind=Notification.Kind.ADMIN,
                    title=title, message=message,
                )
                for recipient in recipients
            ]
            created = Notification.objects.bulk_create(notifications)

            pushed = sum(1 for notif in created if push_notification(notif))

            logger.info(
                "Bildirishnoma yuborildi: %s -> %s foydalanuvchi (scope=%s, telegram=%s)",
                request.user.username, len(created), scope, pushed,
            )
            messages.success(
                request,
                f"Bildirishnoma {len(created)} ta foydalanuvchiga yuborildi! "
                f"({pushed} tasiga Telegram orqali ham yetkazildi.)",
            )
            return redirect("notifications:admin_send_notification")
    else:
        form = BroadcastNotificationForm()

    return render(request, "notifications/admin_send_notification.html", {
        "form": form, "active_menu": "notifications",
    })
