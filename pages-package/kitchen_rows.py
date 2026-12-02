"""Group related kitchen mixer cards in both the carousel and the full catalogue."""
import json
import re
from urllib.parse import urlsplit

from java_search_pages import product_path
from java_editions import AURA

CARD = re.compile(r'<a class="hero mixer-product" href="/([^/?"]+)/">.*?</a>', re.S)
ST = [f"st-{code}-kitchen-mixer" for code in (685, 885, 873)]
JOYOU = "joyou-kitchen-mixer"
HANDLES = {"001": "Cross", "002": "White", "003": "Lever"}
STYLE = """<style>
#kitchen .kitchen-trio{direction:rtl;grid-column:1/-1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(5px,1vw,12px);align-content:center;flex:0 0 min(100%,800px);min-width:0}
#kitchen .kitchen-trio .mixer-product{display:flex;flex-direction:column;margin:0;min-width:0;height:auto}
#kitchen .kitchen-trio .mixer-product img{width:100%;height:auto;max-height:none;aspect-ratio:4/5;object-fit:contain}
#kitchen .kitchen-trio .mixer-product-copy{padding:7px 3px;text-align:center;min-width:0}
#kitchen .kitchen-trio .mixer-product-copy strong{font-size:clamp(12px,2.9vw,18px)}
#kitchen .kitchen-trio .mixer-product-copy small{font-size:clamp(11px,2.6vw,15px)}
</style>"""


def row(cards):
    return '<div class="kitchen-trio">' + ''.join(cards) + '</div>'


def card(href, photo, title, model, price):
    return (f'<a class="hero mixer-product" href="{href}"><img width="790" height="988" '
            f'src="{photo}" alt="{title} {model}" loading="lazy" decoding="async">'
            f'<div class="mixer-product-copy"><strong>{title}</strong>'
            f'<small><bdi dir="ltr" lang="en">{model}</bdi></small>'
            f'<span dir="ltr">{price}</span></div></a>')


def kitchen_rows(output):
    source = (output / "kitchen-mixers/index.html").read_text()
    cards = {match[1]: match[0] for match in CARD.finditer(source)}
    rows = {slug: "" for slug in ST}
    rows[ST[0]] = row(cards[slug].replace("Kitchen Mixer S.T", "S.T") for slug in ST)
    price = re.search(r'<span dir="ltr">([^<]+)</span>', cards[JOYOU])[1]
    rows[JOYOU] = row(card(f"/{JOYOU}/?model={code}", f"/assets/{JOYOU}-{handle.lower()}-01.webp",
                           "خلاط مجلى جويو", f"JOYOU {code}", price) for code, handle in HANDLES.items())
    for original, model, _, _ in AURA:
        if model not in ("kitchen", "wall-kitchen"):
            continue
        mounting = "شك" if model == "kitchen" else "جداري"
        cube = "java-mix-cube-" + model + "-mixer"
        group = [re.sub(r'(<small><bdi[^>]*>).*?(</bdi></small>)', r'\g<1>CUBE\2', cards[cube])]
        for edition, name in (("aura", "أورا"), ("nova", "نوفا")):
            path = product_path(edition, original, model)
            page = (output / path.strip("/") / "index.html").read_text()
            schemas = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S)
            variants = next(obj["hasVariant"] for obj in map(json.loads, schemas) if "hasVariant" in obj)
            chrome = next(item for item in variants if item["url"].endswith("?color=chrome"))
            group.append(card(path + "?color=chrome", urlsplit(chrome["image"]).path,
                              f"خلاط مجلى جافا {name} {mounting}", edition.upper(), f'${chrome["offers"]["price"]}'))
        rows[cube] = row(group)
    return rows


def apply_rows(page, rows):
    start = page.find('id="kitchen"')
    if start == -1:
        return page
    end = page.index('</section>', start)
    section = CARD.sub(lambda m: rows.get(m[1], m[0]), page[start:end])
    if 'class="kitchen-trio"' not in section:
        return page
    return (page[:start] + section + page[end:]).replace("</title>", "</title>" + STYLE, 1)
