import logging

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from accounts.mixins import role_required
from accounts.models import User
from .forms import GroupForm
from .models import Group

logger = logging.getLogger("mojiza")


@role_required(User.Role.ADMIN)
def group_list(request):
    qs = Group.objects.select_related("teacher")

    query = request.GET.get("q", "").strip()
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(code__icontains=query))

    status = request.GET.get("status", "")
    if status == "active":
        qs = qs.filter(is_active=True)
    elif status == "inactive":
        qs = qs.filter(is_active=False)

    qs = qs.order_by("name")
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "groups/group_list.html", {
        "page_obj": page_obj, "query": query, "status": status, "active_menu": "groups",
    })


@role_required(User.Role.ADMIN)
def group_create(request):
    if request.method == "POST":
        form = GroupForm(request.POST)
        if form.is_valid():
            group = form.save()
            logger.info("Yangi guruh yaratildi: %s — administrator: %s", group.name, request.user.username)
            messages.success(request, f"'{group.name}' guruhi muvaffaqiyatli yaratildi!")
            return redirect("groups:group_list")
    else:
        form = GroupForm()
    return render(request, "groups/group_form.html", {
        "form": form, "active_menu": "groups", "is_create": True,
    })


@role_required(User.Role.ADMIN)
def group_update(request, pk):
    group = get_object_or_404(Group, pk=pk)
    if request.method == "POST":
        form = GroupForm(request.POST, instance=group)
        if form.is_valid():
            form.save()
            logger.info("Guruh tahrirlandi: %s — administrator: %s", group.name, request.user.username)
            messages.success(request, "Guruh ma'lumotlari muvaffaqiyatli yangilandi!")
            return redirect("groups:group_list")
    else:
        form = GroupForm(instance=group)
    return render(request, "groups/group_form.html", {
        "form": form, "active_menu": "groups", "is_create": False, "group_obj": group,
    })


@role_required(User.Role.ADMIN)
def group_detail(request, pk):
    group = get_object_or_404(Group, pk=pk)
    children = group.children.all()
    return render(request, "groups/group_detail.html", {
        "group_obj": group, "children": children, "active_menu": "groups",
    })


@role_required(User.Role.ADMIN)
@require_POST
def group_delete(request, pk):
    group = get_object_or_404(Group, pk=pk)
    name = group.name
    group.delete()
    logger.info("Guruh o'chirildi: %s — administrator: %s", name, request.user.username)
    messages.success(request, f"'{name}' guruhi muvaffaqiyatli o'chirildi.")
    return redirect("groups:group_list")
