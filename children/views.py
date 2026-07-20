import logging

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from accounts.mixins import role_required
from accounts.models import User
from groups.models import Group
from .forms import ChildForm
from .models import Child

logger = logging.getLogger("mojiza")


@role_required(User.Role.ADMIN)
def child_list(request):
    qs = Child.objects.select_related("parent", "group", "teacher")

    query = request.GET.get("q", "").strip()
    if query:
        qs = qs.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query) |
            Q(middle_name__icontains=query) | Q(parent__first_name__icontains=query) |
            Q(parent__last_name__icontains=query)
        )

    status = request.GET.get("status", "")
    if status == "active":
        qs = qs.filter(is_active=True)
    elif status == "inactive":
        qs = qs.filter(is_active=False)

    group_id = request.GET.get("group", "")
    if group_id:
        qs = qs.filter(group_id=group_id)

    gender = request.GET.get("gender", "")
    if gender:
        qs = qs.filter(gender=gender)

    qs = qs.order_by("last_name", "first_name")
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "children/child_list.html", {
        "page_obj": page_obj, "query": query, "status": status,
        "selected_group": group_id, "selected_gender": gender,
        "groups": Group.objects.filter(is_active=True),
        "active_menu": "children",
    })


@role_required(User.Role.ADMIN)
def child_create(request):
    if request.method == "POST":
        form = ChildForm(request.POST, request.FILES)
        if form.is_valid():
            child = form.save(commit=False)
            child.created_by = request.user
            child.save()
            logger.info("Yangi bola qo'shildi: %s — administrator: %s", child.full_name, request.user.username)
            messages.success(request, f"{child.full_name} muvaffaqiyatli qo'shildi!")
            return redirect("children:child_list")
    else:
        form = ChildForm()
    return render(request, "children/child_form.html", {
        "form": form, "active_menu": "children", "is_create": True,
    })


@role_required(User.Role.ADMIN)
def child_update(request, pk):
    child = get_object_or_404(Child, pk=pk)
    if request.method == "POST":
        form = ChildForm(request.POST, request.FILES, instance=child)
        if form.is_valid():
            form.save()
            logger.info("Bola ma'lumotlari tahrirlandi: %s — administrator: %s", child.full_name, request.user.username)
            messages.success(request, "Ma'lumotlar muvaffaqiyatli yangilandi!")
            return redirect("children:child_list")
    else:
        form = ChildForm(instance=child)
    return render(request, "children/child_form.html", {
        "form": form, "active_menu": "children", "is_create": False, "child_obj": child,
    })


@role_required(User.Role.ADMIN)
def child_detail(request, pk):
    child = get_object_or_404(Child, pk=pk)
    return render(request, "children/child_detail.html", {
        "child_obj": child, "active_menu": "children",
    })


@role_required(User.Role.ADMIN)
@require_POST
def child_delete(request, pk):
    child = get_object_or_404(Child, pk=pk)
    name = child.full_name
    child.delete()
    logger.info("Bola o'chirildi: %s — administrator: %s", name, request.user.username)
    messages.success(request, f"{name} muvaffaqiyatli o'chirildi.")
    return redirect("children:child_list")


# =========================================================
# 3-BOSQICH: Ota-ona uchun — faqat o'z farzandlarini ko'rish
# =========================================================
from datetime import date
import calendar as pycalendar

from care_notes.models import TeacherNote
from development.models import ChildDevelopment
from attendance.models import Attendance


@role_required(User.Role.PARENT)
def parent_child_list(request):
    """
    Ota-onaning farzandlari ro'yxati.
    Agar bitta bola bo'lsa — to'g'ridan-to'g'ri uning sahifasiga yo'naltiriladi.
    Bir nechta bo'lsa — kartalar ko'rinishida chiqadi.
    """
    my_children = Child.objects.filter(parent=request.user).select_related("group", "teacher")

    if my_children.count() == 1:
        return redirect("children:parent_child_detail", pk=my_children.first().pk)

    return render(request, "children/parent_child_list.html", {
        "children": my_children, "active_menu": "my_children",
    })


@role_required(User.Role.PARENT)
def parent_child_detail(request, pk):
    """
    Bolaning to'liq profili — faqat shu bolaning ota-onasi ko'ra oladi.
    URL orqali boshqa bolaning ID'sini kiritib ko'rishga urinish 404 bilan yakunlanadi.
    """
    child = get_object_or_404(Child, pk=pk, parent=request.user)

    notes = TeacherNote.objects.filter(child=child).select_related("teacher").order_by("-date", "-created_at")[:20]
    development = getattr(child, "development", None)

    photos = []
    videos = []
    if child.group_id:
        photos = child.group.photos.all()[:12]
        videos = child.group.videos.all()[:6]

    # --- Davomat kalendari (joriy oy, ?year=&month= orqali boshqa oyga o'tish mumkin) ---
    today = date.today()
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))

    records = Attendance.objects.filter(child=child, date__year=year, date__month=month)
    records_by_day = {r.date.day: r for r in records}

    cal = pycalendar.Calendar(firstweekday=0)
    month_days = cal.monthdayscalendar(year, month)

    prev_month = month - 1 or 12
    prev_year = year - 1 if month == 1 else year
    next_month = month + 1 if month < 12 else 1
    next_year = year + 1 if month == 12 else year

    context = {
        "child_obj": child,
        "notes": notes,
        "development": development,
        "photos": photos,
        "videos": videos,
        "month_days": month_days,
        "records_by_day": records_by_day,
        "current_year": year,
        "current_month": month,
        "month_name": pycalendar.month_name[month],
        "prev_year": prev_year, "prev_month": prev_month,
        "next_year": next_year, "next_month": next_month,
        "active_menu": "my_children",
    }
    return render(request, "children/parent_child_detail.html", context)
