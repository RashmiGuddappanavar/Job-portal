from django import template
from categories.models import Category

register = template.Library()


@register.simple_tag
def get_all_categories():
    """Return all categories for template use"""
    return Category.objects.all().order_by("name")
