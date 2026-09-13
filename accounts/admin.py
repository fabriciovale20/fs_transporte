from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "first_name", "last_name", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff", "is_superuser")
    fieldsets = UserAdmin.fieldsets + (
        (
            "Dados adicionais",
            {
                "fields": ("role", "phone_number", "must_change_password"),
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Dados adicionais",
            {
                "fields": ("first_name", "last_name", "email", "role", "phone_number"),
            },
        ),
    )
    search_fields = ("username", "first_name", "last_name", "email", "phone_number")
