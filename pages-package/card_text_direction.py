"""Isolate model codes, measurements and prices embedded in Arabic card copy."""
from functools import lru_cache
from html import escape, unescape
import re

CARD = re.compile(
    r'<a\b[^>]*\bclass="[^"]*\b(?:mixer-product|concealed-accessory-card)\b[^"]*"[^>]*>.*?</a>',
    re.S,
)
FIELD = re.compile(r'(<(strong|small|span)\b[^>]*>)([^<>]+)(</\2>)')
MEASURE_HEADING = re.compile(r'(<(h1) data-screen-heading lang="ar" dir="rtl">)([^<>]*[×Ø][^<>]*)(</h1>)')
ARABIC = re.compile(r'[\u0621-\u064A]')
LTR_RUN = re.compile(
    r'\$[0-9][0-9,.]*'
    r'|(?:Ø\s*)?[0-9]+(?:[.,][0-9]+)?(?:\s*[×xX]\s*[0-9]+(?:[.,][0-9]+)?){1,2}(?:\s*(?:cm|سم))?'
    r'|Ø\s*[0-9]+(?:[.,][0-9]+)?(?:\s*سم)?'
    r'|[A-Za-z0-9][A-Za-z0-9.®°&/+_-]*(?:[ \t]+[A-Za-z0-9][A-Za-z0-9.®°&/+_-]*)*'
)


def isolate_field(match):
    value = unescape(match[3])
    if not ARABIC.search(value):
        return match[0]
    parts = []
    end = 0
    for token in LTR_RUN.finditer(value):
        text = token[0]
        unit = re.search(r'\s*سم$', text)
        if unit:
            formatted = ('<span class="product-measure"><bdi dir="ltr">'
                         + escape(text[:unit.start()], quote=False) + '</bdi>'
                         + escape(unit[0], quote=False) + '</span>')
        else:
            measure = ' class="product-measure"' if '×' in text or text.startswith('Ø') else ''
            formatted = '<bdi dir="ltr"' + measure + '>' + escape(text, quote=False) + '</bdi>'
        parts.extend((escape(value[end:token.start()], quote=False), formatted))
        end = token.end()
    if not parts:
        return match[0]
    return match[1] + ''.join(parts) + escape(value[end:], quote=False) + match[4]

@lru_cache(maxsize=4096)
def isolate_card(markup):
    markup = FIELD.sub(isolate_field, markup)
    return re.sub(r'(</(?:strong|small)>)(?=<(?:small|span)\b)', r'\1 ', markup)


def isolate_card_text(page):
    page = CARD.sub(lambda card: isolate_card(card[0]), page)
    return MEASURE_HEADING.sub(isolate_field, page)
