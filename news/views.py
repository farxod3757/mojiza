import logging
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from accounts.mixins import role_required
from accounts.models import User
from .forms import NewsForm
from .models import News

logger = logging.getLogger("mojiza")


@login_required
def news_list(request):
    """Barcha foydalanuvchilar (Admin/Tarbiyachi/Ota-ona) uchun yangiliklar ro'yxati."""
    items = News.objects.filter(is_published=True)
    return render(request, "news/news_list.html", {"items": items, "active_menu": "news"})


@role_required(User.Role.ADMIN)
def admin_news_list(request):
    items = News.objects.all()
    return render(request, "news/admin_news_list.html", {"items": items, "active_menu": "news"})


@role_required(User.Role.ADMIN)
def admin_news_create(request):
    if request.method == "POST":
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.created_by = request.user
            item.save()
            logger.info("Yangilik joylandi: %s -> %s", request.user.username, item.title)
            messages.success(request, "Yangilik muvaffaqiyatli joylandi!")
            return redirect("news:admin_news_list")
    else:
        form = NewsForm()
    return render(request, "news/admin_news_form.html", {"form": form, "active_menu": "news"})


@role_required(User.Role.ADMIN)
def admin_news_update(request, pk):
    item = get_object_or_404(News, pk=pk)
    if request.method == "POST":
        form = NewsForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Yangilik yangilandi!")
            return redirect("news:admin_news_list")
    else:
        form = NewsForm(instance=item)
    return render(request, "news/admin_news_form.html", {"form": form, "item": item, "active_menu": "news"})


@role_required(User.Role.ADMIN)
def admin_news_delete(request, pk):
    item = get_object_or_404(News, pk=pk)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Yangilik o'chirildi.")
        return redirect("news:admin_news_list")
    return render(request, "news/admin_news_delete.html", {"item": item, "active_menu": "news"})
