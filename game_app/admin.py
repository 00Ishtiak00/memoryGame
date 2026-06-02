from django.contrib import admin

from .models import GameResult


@admin.register(GameResult)
class GameResultAdmin(admin.ModelAdmin):
    list_display = ("user", "difficulty", "score", "moves", "time_seconds", "completed", "completed_at")
    list_filter = ("difficulty", "completed", "completed_at")
    search_fields = ("user__username", "user__full_name")
    ordering = ("-score",)
    readonly_fields = ("completed_at",)
