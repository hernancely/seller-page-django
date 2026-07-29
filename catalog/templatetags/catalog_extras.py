from urllib.parse import quote

from django import template

register = template.Library()


@register.filter
def whatsapp_url(numero, mensaje):
    return f"https://wa.me/{numero}?text={quote(mensaje)}"
