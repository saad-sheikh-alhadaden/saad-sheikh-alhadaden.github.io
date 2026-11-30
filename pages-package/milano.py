"""Use the concealed-set origin badge and logo placement on all Milano product pages."""
import re

PRODUCT_INFO = re.compile(r'<div class="product-info">.*?</section>', re.S)
LOGO = re.compile(r'<img\b(?=[^>]*\bclass="milano-brand")(?=[^>]*\balt="Milano Italy")[^>]*>')
ORIGIN = re.compile(r'<(p|span) class="(?:origin|velato-origin)"[^>]*>Made in Italy</\1>')
PRICE_ROW = re.compile(r'<div class="milano-price-row(?: with-origin)?">\s*(<p class="price-tag"[^>]*>.*?</p>)\s*</div>', re.S)
TITLE = re.compile(
    r'<div class="product-title-row(?: [^"]+)?"[^>]*>.*?</div>'
    r'|<h[12] data-screen-heading[^>]*>.*?</h[12]>(?:\s*<p class="product-model-name"[^>]*>.*?</p>)?',
    re.S,
)
BADGE = '<span class="velato-origin" lang="en" dir="ltr">Made in Italy</span>'


def layout_product(match):
    panel = match[0]
    logos = LOGO.findall(panel)
    if not logos:
        return panel
    quantity = '<div class="qty">'
    if len(logos) != 1 or len(ORIGIN.findall(panel)) != 1 or panel.count(quantity) != 1:
        raise ValueError("Unexpected markup for the Milano origin, logo or purchase controls")
    logo = logos[0]
    panel = ORIGIN.sub("", panel).replace(logo, "")
    panel = PRICE_ROW.sub(r'\1', panel)
    panel, titles = TITLE.subn(lambda m: m[0] + BADGE, panel, count=1)
    if not titles:
        raise ValueError("Missing Milano product heading")
    return panel.replace(quantity, f'<div class="milano-price-row">{logo}</div>' + quantity)


def align_milano_branding(output):
    for page in output.rglob("index.html"):
        html = page.read_text()
        if 'alt="Milano Italy"' in html:
            page.write_text(PRODUCT_INFO.sub(layout_product, html))
