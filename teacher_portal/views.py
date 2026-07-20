import logging
from datetime import date, datetime

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from accounts.mixins import role_required
from accounts.models import User
from attendance.models import Attendance
from care_notes.models import TeacherNote, DailyActivity
from children.models import Child
from development.models import ChildDevelopment
from groups.models import Group

from .forms import (
    TeacherNoteForm, ChildDevelopmentForm, DailyActivityForm,
    PhotoUploadForm, VideoUploadForm,
)

logger = logging.getLogger("mojiza")


def _teacher_groups(user):
    """Tarbiyachiga biriktirilgan barcha faol guruhlar."""
    return Group.objects.filter(teacher=user, is_active=True)


def _teacher_children(user):
    """
    Tarbiyachiga tegishli barcha bolalar — yoki bevosita 'teacher' maydoni
    orqali, yoki uning guruhi orqali biriktirilgan. Xavfsizlik nuqtai
    nazaridan barcha teacher_portal view'lari shu funksiyadan foydalanadi.
    """
    return Child.objects.filter(
        Q(teacher=user) | Q(group__teacher=user), is_active=True
    ).distinct().select_related("group", "parent")


def _get_owned_child_or_404(user, pk):
    """Faqat shu tarbiyachiga tegishli bolani qaytaradi, aks holda 404."""
    return get_object_or_404(_teacher_children(user), pk=pk)


@role_required(User.Role.TEACHER)
def my_group(request):
    """Tarbiyachining o'z guruhi(lari) va ulardagi bolalar ro'yxati."""
    groups = _teacher_groups(request.user)
    children = _teacher_children(request.user)
    return render(request, "teacher_portal/my_group.html", {
        "groups": groups, "children": children, "active_menu": "my_group",
    })


@role_required(User.Role.TEACHER)
def child_detail(request, pk):
    """Bolaning to'liq profili — tarbiyachi tomonidan boshqarish uchun."""
    child = _get_owned_child_or_404(request.user, pk)
    notes = child.teacher_notes.select_related("teacher").all()[:20]
    development, _ = ChildDevelopment.objects.get_or_create(child=child)

    return render(request, "teacher_portal/child_detail.html", {
        "child_obj": child, "notes": notes, "development": development,
        "active_menu": "my_group",
    })


@role_required(User.Role.TEACHER)
def add_note(request, pk):
    """Bola uchun kundalik izoh yozish."""
    child = _get_owned_child_or_404(request.user, pk)
    if request.method == "POST":
        form = TeacherNoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.child = child
            note.teacher = request.user
            note.save()
            logger.info("Yangi izoh yozildi: %s -> %s", request.user.username, child)
            messages.success(request, "Izoh muvaffaqiyatli saqlandi!")
            return redirect("teacher_portal:child_detail", pk=child.pk)
    else:
        form = TeacherNoteForm(initial={"date": date.today()})
    return render(request, "teacher_portal/add_note.html", {
        "form": form, "child_obj": child, "active_menu": "my_group",
    })


@role_required(User.Role.TEACHER)
def update_development(request, pk):
    """Bola rivojlanish ko'rsatkichlarini baholash/yangilash."""
    child = _get_owned_child_or_404(request.user, pk)
    development, _ = ChildDevelopment.objects.get_or_create(child=child)

    if request.method == "POST":
        form = ChildDevelopmentForm(request.POST, instance=development)
        if form.is_valid():
            dev = form.save(commit=False)
            dev.updated_by = request.user
            dev.save()
            logger.info("Rivojlanish yangilandi: %s -> %s", request.user.username, child)
            messages.success(request, "Rivojlanish ko'rsatkichlari yangilandi!")
            return redirect("teacher_portal:child_detail", pk=child.pk)
    else:
        form = ChildDevelopmentForm(instance=development)
    return render(request, "teacher_portal/update_development.html", {
        "form": form, "child_obj": child, "active_menu": "my_group",
    })


@role_required(User.Role.TEACHER)
def attendance_sheet(request):
    """
    Guruh uchun kunlik davomat belgilash. GET parametrlar: ?group=<id>&date=YYYY-MM-DD
    """
    groups = _teacher_groups(request.user)
    if not groups.exists():
        messages.warning(request, "Sizga hali guruh biriktirilmagan.")
        return render(request, "teacher_portal/attendance_sheet.html", {
            "groups": groups, "active_menu": "attendance",
        })

    group_id = request.GET.get("group") or request.POST.get("group") or groups.first().id
    selected_group = get_object_or_404(groups, id=group_id)

    date_str = request.GET.get("date") or request.POST.get("date")
    selected_date = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else date.today()

    children = Child.objects.filter(group=selected_group, is_active=True).order_by("last_name", "first_name")
    existing = {a.child_id: a for a in Attendance.objects.filter(child__in=children, date=selected_date)}

    if request.method == "POST":
        for child in children:
            status = request.POST.get(f"status_{child.id}")
            note = request.POST.get(f"note_{child.id}", "")
            if status:
                Attendance.objects.update_or_create(
                    child=child, date=selected_date,
                    defaults={"status": status, "note": note, "marked_by": request.user},
                )
        logger.info("Davomat belgilandi: %s -> guruh %s, sana %s", request.user.username, selected_group, selected_date)
        messages.success(request, f"{selected_date} sanasi uchun davomat saqlandi!")
        return redirect(f"/teacher/attendance/?group={selected_group.id}&date={selected_date}")

    return render(request, "teacher_portal/attendance_sheet.html", {
        "groups": groups, "selected_group": selected_group, "selected_date": selected_date,
        "children": children, "existing": existing, "active_menu": "attendance",
        "status_choices": Attendance.Status.choices,
    })


@role_required(User.Role.TEACHER)
def gallery_upload(request):
    """Guruh uchun rasm yoki video yuklash."""
    groups = _teacher_groups(request.user)
    if not groups.exists():
        messages.warning(request, "Sizga hali guruh biriktirilmagan.")
        return redirect("teacher_portal:my_group")

    upload_type = request.GET.get("type", "photo")
    group_id = request.GET.get("group") or request.POST.get("group") or groups.first().id
    selected_group = get_object_or_404(groups, id=group_id)

    form_class = PhotoUploadForm if upload_type == "photo" else VideoUploadForm

    if request.method == "POST":
        form = form_class(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.group = selected_group
            item.uploaded_by = request.user
            item.save()
            logger.info("Galereya fayli yuklandi: %s -> %s (%s)", request.user.username, selected_group, upload_type)
            messages.success(request, "Fayl muvaffaqiyatli yuklandi!")
            return redirect(f"/teacher/gallery/?group={selected_group.id}&type={upload_type}")
    else:
        form = form_class()

    recent_photos = selected_group.photos.all()[:8] if upload_type == "photo" else None
    recent_videos = selected_group.videos.all()[:8] if upload_type == "video" else None

    return render(request, "teacher_portal/gallery_upload.html", {
        "groups": groups, "selected_group": selected_group, "form": form,
        "upload_type": upload_type, "recent_photos": recent_photos, "recent_videos": recent_videos,
        "active_menu": "gallery",
    })


@role_required(User.Role.TEACHER)
def daily_activities(request):
    """Guruh uchun kunlik mashg'ulotlar ro'yxati va qo'shish."""
    groups = _teacher_groups(request.user)
    if not groups.exists():
        messages.warning(request, "Sizga hali guruh biriktirilmagan.")
        return render(request, "teacher_portal/daily_activities.html", {
            "groups": groups, "active_menu": "activities",
        })

    group_id = request.GET.get("group") or request.POST.get("group") or groups.first().id
    selected_group = get_object_or_404(groups, id=group_id)

    if request.method == "POST":
        form = DailyActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.group = selected_group
            activity.teacher = request.user
            activity.save()
            messages.success(request, "Mashg'ulot muvaffaqiyatli qo'shildi!")
            return redirect(f"/teacher/activities/?group={selected_group.id}")
    else:
        form = DailyActivityForm(initial={"date": date.today()})

    activities = selected_group.daily_activities.all()[:20]
    return render(request, "teacher_portal/daily_activities.html", {
        "groups": groups, "selected_group": selected_group, "form": form,
        "activities": activities, "active_menu": "activities",
    })
