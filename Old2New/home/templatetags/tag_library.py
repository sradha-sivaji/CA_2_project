from django import template

register = template.Library()

@register.filter
def to_int_progress(daysleft):
    try:
        value = int(daysleft)
        if value == 0:
            return 100  # Full bar for delivered
        return max(0, min(100, 100 - value * 10))  # Customize scaling 
    except (ValueError, TypeError):
        return 0  # fallback if conversion fails