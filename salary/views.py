import logging
from datetime import date

from django.contrib import messages
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.mixins import role_required
from accounts.models import User

from .forms import SalaryRecordForm
from .models import SalaryRecord

logger = logging.getLogger("mojiza")


def _current_month():
    return date.today().strftime("%Y-%m")


def _recent_months(count=12):
    """Oxirgi N oyni 'YYYY-MM' formatida, eng yangisi birinchi bo'lib qaytaradi."""
    months = []
    today = date.today()
    year, month = today.year, today.month
    for _ in range(count):
        months.append(f"{year:04d}-{month:02d}")
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    return months


@role_required(User.Role.ADMIN)
def admin_salary_list(request):
    """Tanlangan oy uchun barcha tarbiyachilarning oylik holati."""
    selected_month = request.GET.get("month") or _current_month()
    teachers = User.objects.filter(role=User.Role.TEACHER).order_by("last_name", "first_name")
    records = {
        r.teacher_id: r
        for r in SalaryRecord.objects.filter(month=selected_month)
    }
    rows = [{"teacher": t, "record": records.get(t.id)} for t in teachers]

    return render(request, "salary/admin_salary_list.html", {
        "rows": rows, "selected_month": selected_month, "months": _recent_months(),
        "active_menu": "salary",
    })


@role_required(User.Role.ADMIN)
def admin_salary_set(request, teacher_id, month):
    """Tarbiyachining ma'lum bir oy uchun oyligini belgilash / tahrirlash."""
    teacher = get_object_or_404(User, id=teacher_id, role=User.Role.TEACHER)
    record, created = SalaryRecord.objects.get_or_create(
        teacher=teacher, month=month, defaults={"created_by": request.user},
    )

    if request.method == "POST":
        form = SalaryRecordForm(request.POST, instance=record)
        if form.is_valid():
            rec = form.save(commit=False)
            rec.updated_by = request.user
            rec.save()
            logger.info(
                "Oylik belgilandi: %s -> %s (%s), summa=%s",
                request.user.username, teacher.username, month, rec.total_amount,
            )
            messages.success(request, f"{teacher.get_full_name_with_middle()} uchun {month} oyi oyligi saqlandi!")
            return redirect(f"/salary/admin/?month={month}")
    else:
        form = SalaryRecordForm(instance=record)

    return render(request, "salary/admin_salary_set.html", {
        "form": form, "teacher": teacher, "month": month, "record": record,
        "active_menu": "salary",
    })


@role_required(User.Role.ADMIN)
@require_POST
def admin_mark_paid(request, pk):
    """Oylik to'langanligini belgilash / bekor qilish."""
    record = get_object_or_404(SalaryRecord, pk=pk)
    record.is_paid = not record.is_paid
    record.paid_at = timezone.now() if record.is_paid else None
    record.updated_by = request.user
    record.save(update_fields=["is_paid", "paid_at", "updated_by"])
    logger.info(
        "Oylik to'lov holati o'zgartirildi: %s -> %s (%s) = %s",
        request.user.username, record.teacher.username, record.month, record.is_paid,
    )
    messages.success(request, "To'lov holati yangilandi!")
    return redirect(f"/salary/admin/?month={record.month}")


@role_required(User.Role.ADMIN)
def admin_salary_report(request):
    """Tanlangan oy bo'yicha umumiy hisobot: jami oylik, bonus, jarima, to'langan/kutilmoqda."""
    selected_month = request.GET.get("month") or _current_month()
    records = SalaryRecord.objects.filter(month=selected_month).select_related("teacher")

    totals = records.aggregate(
        base_total=Sum("base_amount"), bonus_total=Sum("bonus"), penalty_total=Sum("penalty"),
    )
    paid_records = records.filter(is_paid=True)
    unpaid_records = records.filter(is_paid=False)

    context = {
        "records": records,
        "selected_month": selected_month,
        "months": _recent_months(),
        "base_total": totals["base_total"] or 0,
        "bonus_total": totals["bonus_total"] or 0,
        "penalty_total": totals["penalty_total"] or 0,
        "paid_count": paid_records.count(),
        "unpaid_count": unpaid_records.count(),
        "active_menu": "salary",
    }
    return render(request, "salary/admin_salary_report.html", context)


@role_required(User.Role.TEACHER)
def teacher_my_salary(request):
    """Tarbiyachi faqat o'zining oyligi, bonuslari, jarimalari va to'lov tarixini ko'radi."""
    records = SalaryRecord.objects.filter(teacher=request.user)
    return render(request, "salary/teacher_my_salary.html", {
        "records": records, "active_menu": "my_salary",
    })
