# filepath: shop/templatetags/cart_extras.py
from django import template

register = template.Library()

@register.filter
def multiply(value, arg):
    try:
        return value * arg
    except (ValueError, TypeError):
        return ''

@register.filter
def sum_total(cart_items):
    return sum(item.product.price * item.quantity for item in cart_items)