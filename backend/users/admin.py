from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        "username", "email", "plan", "trading_style",
        "has_completed_onboarding", "is_staff", "date_joined",
    ]
    list_filter = [
        "plan", "trading_style", "preferred_session",
        "risk_tolerance", "experience_level",
        "has_completed_onboarding", "is_staff",
    ]
    search_fields = ["username", "email"]
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Trading Profile",
            {
                "fields": (
                    "plan", "avatar", "bio", "trading_style",
                    "preferred_session", "risk_tolerance",
                    "experience_level", "preferred_markets",
                    "has_completed_onboarding",
                ),
            },
        ),
    )
