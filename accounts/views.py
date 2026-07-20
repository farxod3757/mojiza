import logging

from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView,
)
from django.conf import settings
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView

from .forms import LoginForm, AdminCreateUserForm, CustomSetPasswordForm, CustomPasswordResetForm
from .mixins import role_required
from .models import User

logger = logging.getLogger("mojiza")


class CustomLoginView(LoginView):
    """Premium login sahifasi. Muvaffaqiyatli kirishda rolga qarab tegishli panelga yo'naltiradi."""

    template_name = "accounts/login.html"
    form_class = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        remember_me = form.cleaned_data.get("remember_me")
        response = super().form_valid(form)
        if remember_me:
            self.request.session.set_expiry(settings.SESSION_REMEMBER_ME_AGE)
        else:
            self.request.session.set_expiry(0)  # Brauzer yopilganda tugaydi
        logger.info("Foydalanuvchi tizimga kirdi: %s (rol: %s)", self.request.user.username, self.request.user.role)
        return response

    def get_success_url(self):
        return reverse_lazy("dashboard:redirect")


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("accounts:login")


class CustomPasswordResetView(PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/password_reset_email.html"
    subject_template_name = "accounts/password_reset_subject.txt"
    form_class = CustomPasswordResetForm
    success_url = reverse_lazy("accounts:password_reset_done")


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    form_class = CustomSetPasswordForm
    success_url = reverse_lazy("accounts:password_reset_complete")


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"


@role_required(User.Role.ADMIN)
def admin_create_user(request):
    """Administrator tomonidan yangi Tarbiyachi/Ota-ona akkounti yaratish sahifasi."""
    if request.method == "POST":
        form = AdminCreateUserForm(request.POST)
        if form.is_valid():
            user = form.save(created_by=request.user)
            logger.info("Yangi foydalanuvchi yaratildi: %s (rol: %s) — administrator: %s",
                        user.username, user.role, request.user.username)
            messages.success(request, f"{user.get_full_name() or user.username} muvaffaqiyatli yaratildi!")
            return redirect("accounts:user_list")
    else:
        form = AdminCreateUserForm()
    return render(request, "accounts/admin_create_user.html", {"form": form, "active_menu": "create_user"})


class AdminUserListView(ListView):
    """Administrator uchun barcha Tarbiyachi/Ota-ona akkountlari ro'yxati."""
    model = User
    template_name = "accounts/admin_user_list.html"
    context_object_name = "users"
    paginate_by = 20

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("accounts:login")
        if request.user.role != User.Role.ADMIN:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("Sizda bu sahifaga kirish huquqi yo'q.")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return User.objects.exclude(role=User.Role.ADMIN).order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_menu"] = "user_list"
        return context


# =========================================================
# 2-BOSQICH: Ota-onalarni boshqarish (to'liq CRUD)
# =========================================================
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404

from .forms import ParentForm, TeacherForm


@role_required(User.Role.ADMIN)
def parent_list(request):
    qs = User.objects.filter(role=User.Role.PARENT)

    query = request.GET.get("q", "").strip()
    if query:
        qs = qs.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query) |
            Q(middle_name__icontains=query) | Q(username__icontains=query) |
            Q(phone_number__icontains=query)
        )

    status = request.GET.get("status", "")
    if status == "active":
        qs = qs.filter(is_active=True)
    elif status == "inactive":
        qs = qs.filter(is_active=False)

    qs = qs.order_by("-created_at")
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "accounts/parent_list.html", {
        "page_obj": page_obj, "query": query, "status": status, "active_menu": "parents",
    })


@role_required(User.Role.ADMIN)
def parent_create(request):
    if request.method == "POST":
        form = ParentForm(request.POST)
        if form.is_valid():
            user = form.save(created_by=request.user)
            logger.info("Yangi ota-ona yaratildi: %s — administrator: %s", user.username, request.user.username)
            messages.success(request, f"{user.get_full_name_with_middle()} muvaffaqiyatli qo'shildi!")
            return redirect("accounts:parent_list")
    else:
        form = ParentForm()
    return render(request, "accounts/parent_form.html", {
        "form": form, "active_menu": "parents", "is_create": True,
    })


@role_required(User.Role.ADMIN)
def parent_update(request, pk):
    parent = get_object_or_404(User, pk=pk, role=User.Role.PARENT)
    if request.method == "POST":
        form = ParentForm(request.POST, instance=parent)
        if form.is_valid():
            form.save()
            logger.info("Ota-ona tahrirlandi: %s — administrator: %s", parent.username, request.user.username)
            messages.success(request, "Ma'lumotlar muvaffaqiyatli yangilandi!")
            return redirect("accounts:parent_list")
    else:
        form = ParentForm(instance=parent)
    return render(request, "accounts/parent_form.html", {
        "form": form, "active_menu": "parents", "is_create": False, "parent_obj": parent,
    })


@role_required(User.Role.ADMIN)
def parent_detail(request, pk):
    parent = get_object_or_404(User, pk=pk, role=User.Role.PARENT)
    children = parent.children.all() if hasattr(parent, "children") else []
    return render(request, "accounts/parent_detail.html", {
        "parent_obj": parent, "children": children, "active_menu": "parents",
    })


@role_required(User.Role.ADMIN)
@require_POST
def parent_delete(request, pk):
    parent = get_object_or_404(User, pk=pk, role=User.Role.PARENT)
    name = parent.get_full_name_with_middle()
    parent.delete()
    logger.info("Ota-ona o'chirildi: %s — administrator: %s", name, request.user.username)
    messages.success(request, f"{name} muvaffaqiyatli o'chirildi.")
    return redirect("accounts:parent_list")


# =========================================================
# 2-BOSQICH: Tarbiyachilarni boshqarish (to'liq CRUD)
# =========================================================

@role_required(User.Role.ADMIN)
def teacher_list(request):
    qs = User.objects.filter(role=User.Role.TEACHER)

    query = request.GET.get("q", "").strip()
    if query:
        qs = qs.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query) |
            Q(middle_name__icontains=query) | Q(username__icontains=query) |
            Q(phone_number__icontains=query) | Q(position__icontains=query)
        )

    status = request.GET.get("status", "")
    if status == "active":
        qs = qs.filter(is_active=True)
    elif status == "inactive":
        qs = qs.filter(is_active=False)

    qs = qs.order_by("-created_at")
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "accounts/teacher_list.html", {
        "page_obj": page_obj, "query": query, "status": status, "active_menu": "teachers",
    })


@role_required(User.Role.ADMIN)
def teacher_create(request):
    if request.method == "POST":
        form = TeacherForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(created_by=request.user)
            logger.info("Yangi tarbiyachi yaratildi: %s — administrator: %s", user.username, request.user.username)
            messages.success(request, f"{user.get_full_name_with_middle()} muvaffaqiyatli qo'shildi!")
            return redirect("accounts:teacher_list")
    else:
        form = TeacherForm()
    return render(request, "accounts/teacher_form.html", {
        "form": form, "active_menu": "teachers", "is_create": True,
    })


@role_required(User.Role.ADMIN)
def teacher_update(request, pk):
    teacher = get_object_or_404(User, pk=pk, role=User.Role.TEACHER)
    if request.method == "POST":
        form = TeacherForm(request.POST, request.FILES, instance=teacher)
        if form.is_valid():
            form.save()
            logger.info("Tarbiyachi tahrirlandi: %s — administrator: %s", teacher.username, request.user.username)
            messages.success(request, "Ma'lumotlar muvaffaqiyatli yangilandi!")
            return redirect("accounts:teacher_list")
    else:
        form = TeacherForm(instance=teacher)
    return render(request, "accounts/teacher_form.html", {
        "form": form, "active_menu": "teachers", "is_create": False, "teacher_obj": teacher,
    })


@role_required(User.Role.ADMIN)
def teacher_detail(request, pk):
    teacher = get_object_or_404(User, pk=pk, role=User.Role.TEACHER)
    groups = teacher.assigned_groups.all() if hasattr(teacher, "assigned_groups") else []
    return render(request, "accounts/teacher_detail.html", {
        "teacher_obj": teacher, "groups": groups, "active_menu": "teachers",
    })


@role_required(User.Role.ADMIN)
@require_POST
def teacher_delete(request, pk):
    teacher = get_object_or_404(User, pk=pk, role=User.Role.TEACHER)
    name = teacher.get_full_name_with_middle()
    teacher.delete()
    logger.info("Tarbiyachi o'chirildi: %s — administrator: %s", name, request.user.username)
    messages.success(request, f"{name} muvaffaqiyatli o'chirildi.")
    return redirect("accounts:teacher_list")


# =========================================================
# 4-BOSQICH: Telegram bot — xavfsiz "magic link" orqali kirish
# =========================================================
from django.contrib.auth import login as auth_login
from django.utils import timezone as _timezone
from .models import TelegramLoginToken


def telegram_magic_login(request, token):
    """
    Telegram bot yuborgan bir martalik havola orqali saytga kirish.
    Token 10 daqiqa amal qiladi va faqat bir marta ishlatilishi mumkin.
    """
    login_token = get_object_or_404(TelegramLoginToken, token=token)

    if not login_token.is_valid():
        messages.error(request, "Havola muddati o'tgan yoki allaqachon ishlatilgan. Botdan qaytadan so'rang.")
        return redirect("accounts:login")

    login_token.is_used = True
    login_token.save(update_fields=["is_used"])

    auth_login(request, login_token.user, backend="django.contrib.auth.backends.ModelBackend")
    logger.info("Telegram orqali kirildi: %s", login_token.user.username)
    messages.success(request, "Telegram orqali muvaffaqiyatli kirdingiz!")
    return redirect("dashboard:redirect")
