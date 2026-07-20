"""Rol asosida sahifalarga kirishni cheklovchi mixin va dekoratorlar."""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from functools import wraps
from django.contrib.auth.decorators import login_required


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Class-based view'larda faqat berilgan rol(lar)ga ruxsat beradi."""
    allowed_roles = []

    def test_func(self):
        return self.request.user.role in self.allowed_roles

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied("Sizda bu sahifaga kirish huquqi yo'q.")


def role_required(*roles):
    """Function-based view'lar uchun rol tekshiruvchi dekorator."""
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            if request.user.role not in roles:
                raise PermissionDenied("Sizda bu sahifaga kirish huquqi yo'q.")
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator
