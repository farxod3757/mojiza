import logging
from datetime import date

from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.shortcuts import render, redirect, get_object_or_404

from accounts.mixins import role_required
from accounts.models import User
from attendance.models import Attendance
from children.models import Child
from .forms import TeacherRatingForm
from .models import TeacherRating

logger = logging.getLogger("mojiza")


def _current_month():
    return date.today().strftime("%Y-%m")


@role_required(User.Role.PARENT)
def parent_rate_teacher(request, teacher_pk):
    """Ota-ona o'z farzandining tarbiyachisiga oylik baho beradi."""
    teacher = get_object_or_404(User, pk=teacher_pk, role=User.Role.TEACHER)
    # Ota-onaning shu tarbiyachiga tegishli farzandi borligini tekshirish (xavfsizlik)
    my_child = Child.objects.filter(
        parent=request.user
    ).filter(Q(teacher=teacher) | Q(group__teacher=teacher)).first()

    if not my_child:
        messages.error(request, "Bu tarbiyachi sizning farzandingizga biriktirilmagan.")
        return redirect("dashboard:parent_dashboard")

    month = _current_month()
    existing = TeacherRating.objects.filter(parent=request.user, teacher=teacher, month=month).first()

    if request.method == "POST":
        form = TeacherRatingForm(request.POST, instance=existing)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.parent = request.user
            rating.teacher = teacher
            rating.child = my_child
            rating.month = month
            rating.save()
            logger.info("Tarbiyachi baholandi: %s -> %s (%s yulduz)", request.user.username, teacher, rating.stars)
            messages.success(request, "Bahoyingiz uchun rahmat!")
            return redirect("dashboard:parent_dashboard")
    else:
        form = TeacherRatingForm(instance=existing)

    return render(request, "ratings/parent_rate_teacher.html", {
        "form": form, "teacher": teacher, "existing": existing, "active_menu": "dashboard",
    })


@role_required(User.Role.ADMIN)
def admin_ratings_dashboard(request):
    """
    Oylik statistika: TOP 3 eng yaxshi tarbiyachi (o'rtacha yulduz bo'yicha),
    TOP 10 eng faol bola (shu oydagi 'kelgan' davomat soni bo'yicha).

    Eslatma: loyihada bolalar uchun alohida 'faollik balli' tizimi mavjud
    emasligi sababli, 'faollik' ko'rsatkichi sifatida ushbu oydagi
    davomat (necha kun kelgani) ishlatildi — bu eng yaqin va haqiqiy
    ma'lumotlarga asoslangan mezon.
    """
    month = request.GET.get("month") or _current_month()
    year, mon = int(month.split("-")[0]), int(month.split("-")[1])

    top_teachers = (
        User.objects.filter(role=User.Role.TEACHER, received_ratings__month=month)
        .annotate(avg_stars=Avg("received_ratings__stars"), ratings_count=Count("received_ratings"))
        .order_by("-avg_stars")[:3]
    )

    top_children = (
        Child.objects.filter(
            attendance_records__date__year=year,
            attendance_records__date__month=mon,
            attendance_records__status=Attendance.Status.PRESENT,
        )
        .annotate(present_days=Count("attendance_records"))
        .order_by("-present_days")[:10]
    )

    return render(request, "ratings/admin_ratings_dashboard.html", {
        "top_teachers": top_teachers, "top_children": top_children,
        "month": month, "active_menu": "ratings",
    })
