from django.shortcuts import redirect
from accounts.models import User


class AdminAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/admin"):
            if (
                request.user.is_authenticated
                and not request.user.is_superuser
                and request.user.role != User.Role.ADMINISTRATOR
            ):
                return redirect("dashboard")
        return self.get_response(request)
