"""
Telegram bot Django modellari va ORM'idan foydalanishi uchun
Django muhitini sozlaydi. Har doim bot ishga tushishidan OLDIN import qilinishi shart.
"""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402
django.setup()
