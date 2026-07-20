from django.contrib import admin

from .models import ParentGameStats, GameSession, DiscountHistory


@admin.register(ParentGameStats)
class ParentGameStatsAdmin(admin.ModelAdmin):
    list_display = ("parent", "total_points", "games_played", "best_score", "discount_percent")
    search_fields = ("parent__username", "parent__first_name", "parent__last_name")


@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ("parent", "game_type", "points_earned", "created_at")
    list_filter = ("game_type",)


@admin.register(DiscountHistory)
class DiscountHistoryAdmin(admin.ModelAdmin):
    list_display = ("parent", "percent", "points_at_time", "created_at")
