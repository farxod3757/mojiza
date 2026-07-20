def site_settings(request):
    """Barcha shablonlar uchun global kontekst."""
    unread_count = 0
    unread_chat_count = 0
    if request.user.is_authenticated:
        if getattr(request.user, "role", None) in ("parent", "teacher"):
            unread_count = request.user.notifications.filter(is_read=False).count()
        from chat.services import total_unread_for_user
        unread_chat_count = total_unread_for_user(request.user)
    return {
        "SITE_NAME": "Mojiza",
        "SITE_TAGLINE": "Bog'cha Boshqaruv Tizimi",
        "unread_notifications_count": unread_count,
        "unread_chat_count": unread_chat_count,
    }
