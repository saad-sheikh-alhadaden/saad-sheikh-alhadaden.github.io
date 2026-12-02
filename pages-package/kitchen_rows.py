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
#kitchen .cabinet-gallery a.hero.mixer-product > .mixer-product-copy{
  display:flex;flex-direction:column;align-items:center;text-align:center;
  gap:.28rem;flex:1;padding:.55rem .18rem .62rem;border-bottom:1px solid #9d7d4c40
}
#kitchen .cabinet-gallery a.hero.mixer-product > .mixer-product-copy > small{
  display:block;min-block-size:0;text-align:center;line-height:1.35;overflow-wrap:normal
}
#kitchen .cabinet-gallery a.hero.mixer-product > .mixer-product-copy > span:last-child{
  display:block;border-block-start:0;padding:0;margin-block-start:auto;text-align:center;color:#e3c698
}
#kitchen .kitchen-trio .mixer-product-copy strong{font-size:clamp(12px,2.9vw,18px)}
#kitchen .kitchen-trio .mixer-product-copy small{font-size:clamp(11px,2.6vw,15px);white-space:nowrap}
#kitchen .kitchen-trio .mixer-product-copy > span:last-child{font-size:clamp(11px,2.8vw,16px)}
#kitchen.kitchen-grid .cabinet-gallery{grid-auto-rows:auto;align-items:start}
</style>"""


def row(cards):
    return '<div class="kitchen-trio">' + ''.join(cards) + '</div>'


def card(href, photo, title, model, price):
    return (f'<a class="hero mixer-product" href="{href}"><img width="790" height="988" '
            f'src="{photo}" alt="{title} {model}" loading="lazy" decoding="async">'
            f'<div class="mixer-product-copy"><strong>{title}</strong>'
            f'<small><bdi dir="ltr" lang="en">{model}</bdi></small>'
            f'<span dir="ltr">{price}</span></div></a>')


def cube_brushed_gold(catalog, product_id):
    """Read the exact finish data used by the product page and cart."""
    start = catalog.index("const products = {")
    end = catalog.index("\n};", start)
    line, = re.findall(r'^\s*"' + re.escape(product_id) + r'": (\{[^\n]*\}),?$', catalog[start:end], re.M)
    product = json.loads(line)
    finish = "Brushed Gold"
    price = product.get("prices", {}).get(finish)
    if price is None:
        raise ValueError(f"Missing Brushed Gold price for {product_id}")
    return product["images"][finish], price


def kitchen_rows(output, catalog):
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
        group = []
        for edition, name, finish in (
            ("cube", "كيوب", "brushed-gold"),
            ("aura", "أورا", "black-rose-gold"),
            ("nova", "نوفا", "polished-black-nickel"),
        ):
            path = "/" + cube + "/" if edition == "cube" else product_path(edition, original, model)
            if edition == "cube":
                photo, price = cube_brushed_gold(catalog, cube)
            else:
                page = (output / path.strip("/") / "index.html").read_text()
                schemas = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S)
                variants = next(obj["hasVariant"] for obj in map(json.loads, schemas) if "hasVariant" in obj)
                variant = next(item for item in variants if item["url"].endswith("?color=" + finish))
                photo = urlsplit(variant["image"]).path
                price = variant["offers"]["price"]
            group.append(card(path + "?color=" + finish + "&amp;from=kitchen", photo,
                              f"خلاط مجلى جافا {name} {mounting}", edition.upper(), f'${price}'))
        rows[cube] = row(group)
    return rows


def apply_rows(page, rows, return_script):
    if re.search(r'data-java-model="java-(?:aura|nova)-|data-screen="java-mix-cube-', page):
        page = page.replace("</title>", f'</title><script defer src="{return_script}"></script>', 1)
    start = page.find('id="kitchen"')
    if start == -1:
        return page
    end = page.index('</section>', start)
    section = CARD.sub(lambda m: rows.get(m[1], m[0]), page[start:end])
    if 'class="kitchen-trio"' not in section:
        return page
    return (page[:start] + section + page[end:]).replace("</title>", "</title>" + STYLE, 1)

RETURN_SCRIPT = """(() => {
  const params = new URLSearchParams(location.search);
  const screen = document.documentElement.dataset.screen;
  if (screen === 'java-mix-cube-kitchen-mixer' || screen === 'java-mix-cube-wall-kitchen-mixer') {
    document.addEventListener('DOMContentLoaded', () => {
      const color = javaMixFinishes[params.get('color')];
      const choices = document.getElementById(screen).querySelectorAll('button[data-color]');
      Array.from(choices).find(button => button.dataset.color.toUpperCase() === color)?.click();
    });
  }
  if (params.get('from') !== 'kitchen') return;
  const back = document.getElementById('back');
  if (!back) return;
  const source = document.referrer && new URL(document.referrer);
  const target = new URL('/kitchen-mixers/', location.origin);
  target.searchParams.set('view', 'all');

  function configureReturn() {
    back.href = target.href;
    back.textContent = 'للموديلات';
    back.setAttribute('aria-label', 'الرجوع لخلاطات المجلى');
  }
  window.addEventListener('pageshow', configureReturn);
  back.addEventListener('click', event => {
    if (source && source.origin === location.origin &&
        (source.pathname === '/kitchen-mixers/' || source.pathname === '/')) {
      event.preventDefault();
      event.stopImmediatePropagation();
      history.back();
    }
  }, true);
})();"""
