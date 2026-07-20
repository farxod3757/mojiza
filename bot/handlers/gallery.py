"""Ota-onalar uchun farzandi guruhiga tegishli rasm/video galereyasi (faqat ota-ona)."""
import logging
from aiogram import Router, F
from aiogram.types import Message, FSInputFile
from asgiref.sync import sync_to_async

logger = logging.getLogger("telegram_bot")
router = Router()

ACCESS_DENIED = "⛔ Sizda ushbu bo'limga kirish huquqi mavjud emas."


@sync_to_async
def get_parent_groups(telegram_id):
    from accounts.models import User
    from children.models import Child

    user = User.objects.filter(telegram_id=telegram_id, role=User.Role.PARENT).first()
    if not user:
        return None, []
    group_ids = list(
        Child.objects.filter(parent=user, is_active=True).exclude(group__isnull=True).values_list("group_id", flat=True)
    )
    return user, group_ids


@sync_to_async
def get_recent_photos(group_ids):
    from gallery.models import Photo
    return list(Photo.objects.filter(group_id__in=group_ids)[:5])


@sync_to_async
def get_recent_videos(group_ids):
    from gallery.models import Video
    return list(Video.objects.filter(group_id__in=group_ids)[:5])


@router.message(F.text == "🖼 Rasmlar")
async def recent_photos(message: Message):
    user, group_ids = await get_parent_groups(message.from_user.id)
    if not user:
        await message.answer(ACCESS_DENIED)
        return
    if not group_ids:
        await message.answer("Sizga hali guruh biriktirilmagan.")
        return

    photos = await get_recent_photos(group_ids)
    if not photos:
        await message.answer("Hozircha rasm yo'q.")
        return

    for photo in photos:
        try:
            file = FSInputFile(photo.image.path)
            await message.answer_photo(file, caption=photo.caption or None)
        except (FileNotFoundError, ValueError):
            logger.warning("Rasm fayli topilmadi: %s", photo.image.name)


@router.message(F.text == "🎥 Videolar")
async def recent_videos(message: Message):
    user, group_ids = await get_parent_groups(message.from_user.id)
    if not user:
        await message.answer(ACCESS_DENIED)
        return
    if not group_ids:
        await message.answer("Sizga hali guruh biriktirilmagan.")
        return

    videos = await get_recent_videos(group_ids)
    if not videos:
        await message.answer("Hozircha video yo'q.")
        return

    for video in videos:
        if video.video_file:
            try:
                file = FSInputFile(video.video_file.path)
                await message.answer_video(file, caption=video.caption or None)
                continue
            except (FileNotFoundError, ValueError):
                logger.warning("Video fayli topilmadi: %s", video.video_file.name)
        if video.video_url:
            await message.answer(f"🎥 {video.caption or 'Video'}\n{video.video_url}")
