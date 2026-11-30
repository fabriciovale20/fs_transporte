from types import MethodType

from django.contrib import admin
from django.shortcuts import redirect

from accounts.models import User


def configure_admin_site():
    original_login = admin.site.login

    def has_permission(self, request):
        return (
            request.user.is_active
            and request.user.is_staff
            and (
                request.user.is_superuser
                or getattr(request.user, "role", None) == User.Role.ADMINISTRATOR
            )
        )

    def login(self, request, extra_context=None):
        if request.user.is_authenticated and not self.has_permission(request):
            return redirect("dashboard")
        return original_login(request, extra_context=extra_context)

    admin.site.has_permission = MethodType(has_permission, admin.site)
    admin.site.login = MethodType(login, admin.site)
