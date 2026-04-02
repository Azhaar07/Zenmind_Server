from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        (
            "ZenMind Preferences",
            {"fields": ("preferred_energy", "preferred_focus_start", "average_session_minutes", "timezone")},
        ),
    )
    list_display = ("username", "email", "preferred_energy", "average_session_minutes", "is_staff")

