from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("system-admin/", admin.site.urls),  # Django's o'ziga xos texnik admin (faqat superuser uchun)
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("groups/", include("groups.urls")),
    path("children/", include("children.urls")),
    path("notifications/", include("notifications.urls")),
    path("chat/", include("chat.urls")),
    path("salary/", include("salary.urls")),
    path("teacher/", include("teacher_portal.urls")),
    path("payments/", include("payments.urls")),
    path("feedback/", include("feedback.urls")),
    path("news/", include("news.urls")),
    path("ratings/", include("ratings.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / "static")

handler404 = "core.views.custom_404"
handler500 = "core.views.custom_500"

admin.site.site_header = "Mojiza — Tizim boshqaruvi"
admin.site.site_title = "Mojiza Admin"
admin.site.index_title = "Texnik boshqaruv paneli"
