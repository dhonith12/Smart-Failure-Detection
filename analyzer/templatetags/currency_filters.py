from django import template
from django.template.defaultfilters import floatformat

register = template.Library()


def _format_inr(value):
    v = float(value)
    if v >= 1_00_00_000:
        return f"₹{v / 1_00_00_000:.1f}Cr"
    if v >= 1_00_000:
        return f"₹{v / 1_00_000:.1f}L"
    if v >= 1_000:
        return f"₹{v / 1_000:.1f}K"
    return f"₹{v:,.0f}"


def _format_standard(value, symbol):
    v = float(value)
    if v >= 1_000_000_000:
        return f"{symbol}{v / 1_000_000_000:.1f}B"
    if v >= 1_000_000:
        return f"{symbol}{v / 1_000_000:.1f}M"
    if v >= 1_000:
        return f"{symbol}{v / 1_000:.1f}K"
    return f"{symbol}{v:,.0f}"


SYMBOLS = {
    'INR': '₹', 'USD': '$', 'EUR': '€', 'GBP': '£',
    'JPY': '¥', 'AUD': 'A$', 'CAD': 'C$', 'SGD': 'S$', 'AED': 'د.إ',
}


@register.filter
def currency_format(value, currency='INR'):
    if value is None:
        return ''
    symbol = SYMBOLS.get(currency, '₹')
    if currency == 'INR':
        return _format_inr(value)
    return _format_standard(value, symbol)


@register.filter
def human_format(value):
    v = float(value)
    if v >= 1_00_00_000:
        return f"{v / 1_00_00_000:.1f}Cr"
    if v >= 1_00_000:
        return f"{v / 1_00_000:.1f}L"
    if v >= 1_000:
        return f"{v / 1_000:.1f}K"
    return f"{v:,.0f}"
