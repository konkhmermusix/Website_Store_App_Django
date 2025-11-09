# In your app/templatetags/custom_tags.py
from django import template
register = template.Library()

@register.filter
def multiply(qty, price):
    return qty * price
