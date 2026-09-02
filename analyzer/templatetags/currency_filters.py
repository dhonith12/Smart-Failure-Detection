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


PDF_SYMBOLS = {
    'INR': 'Rs.', 'USD': '$', 'EUR': 'EUR ', 'GBP': 'GBP ',
    'JPY': 'JPY ', 'AUD': 'AUD ', 'CAD': 'CAD ', 'SGD': 'S$', 'AED': 'AED ',
}


def _format_pdf_inr(value):
    v = float(value)
    if v >= 1_00_00_000:
        return f"Rs.{v / 1_00_00_000:.1f}Cr"
    if v >= 1_00_000:
        return f"Rs.{v / 1_00_000:.1f}L"
    if v >= 1_000:
        return f"Rs.{v / 1_000:.1f}K"
    return f"Rs.{v:,.0f}"


def _format_pdf_standard(value, symbol):
    v = float(value)
    if v >= 1_000_000_000:
        return f"{symbol}{v / 1_000_000_000:.1f}B"
    if v >= 1_000_000:
        return f"{symbol}{v / 1_000_000:.1f}M"
    if v >= 1_000:
        return f"{symbol}{v / 1_000:.1f}K"
    return f"{symbol}{v:,.0f}"


@register.filter
def currency_pdf(value, currency='INR'):
    """ASCII-safe currency format for PDF generation (Helvetica has no Rs/EUR glyphs)."""
    if value is None:
        return ''
    symbol = PDF_SYMBOLS.get(currency, 'Rs.')
    if currency == 'INR':
        return _format_pdf_inr(value)
    return _format_pdf_standard(value, symbol)


_PDF_CHAR_MAP = {
    '\u20b9': 'Rs.',   # ₹
    '\u20ac': 'EUR ',  # €
    '\u00a3': 'GBP ',  # £
    '\u00a5': 'JPY ',  # ¥
    '\u062f.\u0625': 'AED ',  # د.إ
}


@register.filter
def pdf_safe(value):
    """Replace glyphs unsupported by PDF base fonts (rendered as black squares)."""
    if value is None:
        return value
    text = str(value)
    for char, replacement in _PDF_CHAR_MAP.items():
        text = text.replace(char, replacement)
    return text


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
