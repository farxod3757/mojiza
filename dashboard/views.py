import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model

from accounts.mixins import role_required
from accounts.models import User
from .forms import ProfileUpdateForm, ProfilePasswordChangeForm

logger = logging.getLogger("mojiza")


@login_required
def dashboard_redirect(request):
    """Login qilingandan so'ng foydalanuvchi rolga qarab tegishli panelga yo'naltiriladi."""
    role_map = {
        User.Role.ADMIN: "dashboard:admin_dashboard",
        User.Role.TEACHER: "dashboard:teacher_welcome",
        User.Role.PARENT: "dashboard:parent_welcome",
    }
    return redirect(role_map.get(request.user.role, "accounts:login"))


# =========================================================
# ADMINISTRATOR PANELI
# =========================================================
@role_required(User.Role.ADMIN)
def admin_dashboard(request):
    from groups.models import Group
    from children.models import Child

    context = {
        "total_users": User.objects.exclude(role=User.Role.ADMIN).count(),
        "total_teachers": User.objects.filter(role=User.Role.TEACHER).count(),
        "total_parents": User.objects.filter(role=User.Role.PARENT).count(),
        "active_users": User.objects.filter(is_active=True).exclude(role=User.Role.ADMIN).count(),
        "recent_users": User.objects.exclude(role=User.Role.ADMIN).order_by("-created_at")[:5],
        "total_groups": Group.objects.count(),
        "total_children": Child.objects.count(),
        "active_children": Child.objects.filter(is_active=True).count(),
        "recent_children": Child.objects.select_related("parent", "group").order_by("-created_at")[:5],
        "active_menu": "admin_dashboard",
    }
    return render(request, "dashboard/admin/dashboard.html", context)


# =========================================================
# TARBIYACHI PANELI
# =========================================================
@role_required(User.Role.TEACHER)
def teacher_welcome(request):
    return render(request, "dashboard/teacher/welcome.html", {"active_menu": "welcome"})


@role_required(User.Role.TEACHER)
def teacher_dashboard(request):
    from datetime import date
    from django.db.models import Q

    from children.models import Child
    from attendance.models import Attendance
    from chat.services import total_unread_for_user
    from notifications.models import Notification
    from salary.models import SalaryRecord

    my_children = Child.objects.filter(
        Q(teacher=request.user) | Q(group__teacher=request.user), is_active=True
    ).distinct()

    today = date.today()
    today_records = Attendance.objects.filter(child__in=my_children, date=today)
    attendance_summary = {
        "present": today_records.filter(status=Attendance.Status.PRESENT).count(),
        "absent": today_records.filter(status=Attendance.Status.ABSENT).count(),
        "late": today_records.filter(status=Attendance.Status.LATE).count(),
        "not_marked": my_children.count() - today_records.count(),
    }

    current_month = today.strftime("%Y-%m")
    my_salary = SalaryRecord.objects.filter(teacher=request.user, month=current_month).first()

    context = {
        "total_children": my_children.count(),
        "attendance_summary": attendance_summary,
        "unread_chat_count": total_unread_for_user(request.user),
        "unread_notifications_count": Notification.objects.filter(recipient=request.user, is_read=False).count(),
        "my_salary": my_salary,
        "current_month": current_month,
        "active_menu": "dashboard",
    }
    return render(request, "dashboard/teacher/dashboard.html", context)


@role_required(User.Role.TEACHER)
def teacher_profile(request):
    return _handle_profile(request, "dashboard/teacher/profile.html")


# =========================================================
# OTA-ONA PANELI
# =========================================================
@role_required(User.Role.PARENT)
def parent_welcome(request):
    return render(request, "dashboard/parent/welcome.html", {"active_menu": "welcome"})


@role_required(User.Role.PARENT)
def parent_dashboard(request):
    from children.models import Child
    from notifications.models import Notification
    from games.models import ParentGameStats

    my_children = Child.objects.filter(parent=request.user).select_related("group", "teacher")
    recent_notifications = Notification.objects.filter(recipient=request.user)[:5]
    game_stats, _ = ParentGameStats.objects.get_or_create(parent=request.user)

    context = {
        "my_children": my_children,
        "total_children": my_children.count(),
        "recent_notifications": recent_notifications,
        "unread_count": Notification.objects.filter(recipient=request.user, is_read=False).count(),
        "game_stats": game_stats,
        "active_menu": "dashboard",
    }
    return render(request, "dashboard/parent/dashboard.html", context)


@role_required(User.Role.PARENT)
def parent_profile(request):
    return _handle_profile(request, "dashboard/parent/profile.html")


def _handle_profile(request, template_name):
    """Profil ma'lumotlarini ko'rish va tahrirlash uchun umumiy logika."""
    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil ma'lumotlari muvaffaqiyatli yangilandi!")
            logger.info("Profil yangilandi: %s", request.user.username)
        else:
            messages.error(request, "Formada xatolik bor. Iltimos, tekshirib qayta yuboring.")
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, template_name, {"form": form, "active_menu": "profile"})


@login_required
def change_password(request):
    """Profil sahifasidan parolni o'zgartirish (Tarbiyachi va Ota-ona uchun umumiy)."""
    from django.contrib.auth import update_session_auth_hash

    if request.method == "POST":
        form = ProfilePasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            logger.info("Parol o'zgartirildi: %s", request.user.username)
            messages.success(request, "Parolingiz muvaffaqiyatli yangilandi!")
        else:
            for error in form.errors.values():
                messages.error(request, error.as_text())
    if request.user.role == User.Role.TEACHER:
        return redirect("dashboard:teacher_profile")
    return redirect("dashboard:parent_profile")
