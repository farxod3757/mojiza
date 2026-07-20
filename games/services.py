from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from .models import ParentGameStats, GameSession, DiscountHistory, discount_for_points


@transaction.atomic
def record_game_result(parent, game_type, points_earned):
    """
    O'yin natijasini saqlaydi, statistikani yangilaydi va agar chegirma
    darajasi o'zgargan bo'lsa tarixga yozadi.
    Qaytaradi: (stats, new_discount_percent, changed: bool)
    """
    stats, _ = ParentGameStats.objects.select_for_update().get_or_create(parent=parent)
    old_percent = discount_for_points(stats.total_points)

    GameSession.objects.create(parent=parent, game_type=game_type, points_earned=points_earned)

    stats.total_points += points_earned
    stats.games_played += 1
    stats.best_score = max(stats.best_score, points_earned)
    stats.save(update_fields=["total_points", "games_played", "best_score", "updated_at"])

    new_percent = discount_for_points(stats.total_points)
    changed = new_percent != old_percent
    if changed:
        DiscountHistory.objects.create(parent=parent, percent=new_percent, points_at_time=stats.total_points)

    return stats, new_percent, changed


def monthly_leaderboard(limit=5):
    """Joriy oy uchun TOP ota-onalar reytingi (3-bosqich: 'Har oy TOP ota-onalar reytingi')."""
    now = timezone.now()
    qs = (
        GameSession.objects
        .filter(created_at__year=now.year, created_at__month=now.month)
        .values("parent_id", "parent__first_name", "parent__last_name", "parent__username")
        .annotate(month_points=Sum("points_earned"))
        .order_by("-month_points")[:limit]
    )
    return list(qs)
