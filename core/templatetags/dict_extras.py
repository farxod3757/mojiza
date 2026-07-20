from django import template

register = template.Library()


@register.filter
def dict_get(d, key):
    """Shablonda lug'atdan (dict) o'zgaruvchi kalit bo'yicha qiymat olish uchun filter."""
    if not d:
        return None
    return d.get(key)
