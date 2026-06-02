from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(UserAdmin):
    """Admin panel for users with game stats and block/delete support."""

    list_display = (
        "username", "full_name", "email", "phone_number",
        "highest_score", "total_games_played", "wins",
        "is_active", "is_staff", "created_at",
    )
    list_filter = ("is_active", "is_staff", "is_superuser", "created_at")
    search_fields = ("username", "full_name", "email", "phone_number")
    ordering = ("-highest_score",)
    # "is_active = False" effectively blocks a user from logging in.
    list_editable = ("is_active",)

    readonly_fields = ("created_at", "date_joined", "last_login")

    fieldsets = UserAdmin.fieldsets + (
        (
            "Profile & Game Stats",
            {
                "fields": (
                    "full_name", "phone_number",
                    "highest_score", "total_games_played", "wins",
                    "created_at",
                )
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Profile", {"fields": ("full_name", "email", "phone_number")}),
    )
