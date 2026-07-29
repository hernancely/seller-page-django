from urllib.parse import quote

from django import template

register = template.Library()


@register.filter
def whatsapp_url(numero, mensaje):
    return f"https://wa.me/{numero}?text={quote(mensaje)}"


@register.simple_tag(takes_context=True)
def absolute_url(context, path):
    """Resolve a media/static path to an absolute URL, or '' if path is falsy."""
    if not path:
        return ""
    return context["request"].build_absolute_uri(path)
