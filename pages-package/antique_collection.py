"""Publish the approved Antique strip and cross-list existing products."""

from html import escape, unescape
import json
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from goccia_products import get_panel
from home_showcase import asset
from stock_availability import LABEL, OUT_OF_STOCK

BASE = "https://saad1910.com"
ROUTE = "/antique-collection/"
URL = BASE + ROUTE
TITLE = "آنتيك | شركة سعد شيخ الحدادين"
DESCRIPTION = "مجموعة آنتيك من SAAD: خلاطات للمغسلة والحمّام والمجلى بخطوط كلاسيكية وتفاصيل مستوحاة من القطع العتيقة."
DIVIDER = '<hr class="collection-divider" aria-hidden="true">'
MARK = re.compile(r'<section class="panel" id="collections"[^>]*>.*?</section>', re.S)
SCHEMA = re.compile(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', re.S)
IMAGE = re.compile(r'<div class="product-image"[^>]*>\s*<img[^>]*\bsrc="([^"]+)"', re.S)
PRICE = re.compile(r'<p class="price-tag[^"]*"[^>]*>(.*?)</p>', re.S)
MODEL = re.compile(r'<p class="product-model-name"[^>]*>(.*?)</p>', re.S)
NAME = re.compile(r'<h1\b[^>]*>(.*?)</h1>', re.S)
REGULAR = (
    "milano-antique-c008", "milano-antique-c007",
    "basin-c-037", "antique", "basin-antique-05", "basin-antique-06",
    "basin-antique-07", "basin-antique-01", "basin-antique-02", "basin-antique-03",
    "basin-antique-04", "antique-3in1-kitchen-mixer", "basin-cascade",
)
CLEARANCE = ("clearance-antique-bath-bronze", "clearance-fn-91822h")

CSS = """
#collections .collection-groups > .antique-collection-strip{
 grid-column:1/-1; display:grid; grid-template-columns:42px minmax(0,1fr) 19px;
 align-items:center; gap:11px; min-height:56px; padding:6px 11px 6px 12px;
 margin:1px 0; border:0; border-block:1px solid #80634270; border-radius:0;
 background:linear-gradient(to left,#2b21177d,#1d191300 82%); color:#d5b38a;
 text-align:right; box-shadow:none; text-decoration:none;}
#collections .collection-groups > .antique-collection-strip::after,
#collections .collection-groups > .antique-collection-strip::before{content:none;}
#collections .antique-collection-strip:focus-visible{outline:2px solid #c49862;outline-offset:3px;}
.antique-collection-thumb{height:42px;width:42px;overflow:hidden;border:1px solid #a87e525d;border-radius:6px;}
.antique-collection-thumb img{width:100%;height:100%;display:block;object-fit:cover;object-position:37% 21%;}
.antique-collection-title{display:grid;gap:3px;justify-items:start;line-height:1.04;}
#collections .antique-collection-title strong{color:#f4e3ce;font-size:16px;font-weight:650;}
#collections .antique-collection-title small{color:#b89a79;font:500 9px/1 system-ui;letter-spacing:.18em;}
.antique-collection-strip svg{width:16px;height:16px;justify-self:end;}
.antique-showroom .antique-caption{max-width:31rem;margin:.75rem auto 1.15rem;text-align:center;color:#c8b7a4;line-height:1.65}
.antique-showroom .antique-clearance-heading{margin:1.4rem 0 .75rem;padding-top:1rem;border-top:1px solid #755b3b66;color:#dec2a0;font-size:1.07rem;}
.antique-showroom .antique-final-note{font-size:.76rem;color:#c8b7a4;align-self:start;}
.antique-showroom .stock-card-mark{position:relative;}
.antique-showroom .stock-card-badge{position:absolute;inset-block-start:10px;inset-inline-start:10px;z-index:1;
 padding:.24em .55em;border:1px solid #8a7355;border-radius:5px;background:#201b17;color:#f3dec2;font-size:.75rem;}
"""


RETURN_JS = """
(() => {
  const back = document.getElementById("back");
  if (!back || !document.referrer) return;
  const previous = new URL(document.referrer);
  if (previous.origin !== location.origin || previous.pathname !== "/antique-collection/") return;
  const sync = () => {
    back.href = "/antique-collection/";
    back.setAttribute("aria-label", "العودة لآنتيك");
  };
  sync();
  addEventListener("pageshow", sync);
  // Preserve the actual list position, even when navigation timing is not exposed.
  back.addEventListener("click", event => {
    if (event.defaultPrevented || event.button !== 0 || event.altKey || event.ctrlKey ||
        event.metaKey || event.shiftKey) return;
    if (history.length > 1) {
      event.preventDefault();
      event.stopImmediatePropagation();
      history.back();
    }
  }, true);
})();
"""


def plain(value):
    return unescape(re.sub(r"<[^>]*>", "", value)).strip()


def schema_block(data):
    return '<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", **data}, ensure_ascii=False, separators=(",", ":")
    ).replace("<", "\\u003c") + "</script>"


def collection_schema(routes):
    return {
        "@type": "CollectionPage", "url": URL, "@id": URL + "#collection",
        "name": "آنتيك", "description": DESCRIPTION, "inLanguage": "ar-SY",
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(routes), "itemListElement": [
            {"@type": "ListItem", "position": i, "url": BASE + "/" + slug + "/"}
            for i, slug in enumerate(routes, 1)
        ]},
    }


def product(out, slug):
    document = (out / slug / "index.html").read_text(encoding="utf-8")
    panel = get_panel(document, slug)
    price, name = (plain(pattern.search(panel)[1]) for pattern in (PRICE, NAME))
    if not re.fullmatch(r"\$[\d,]+(?:\.\d{1,2})?", price):
        raise ValueError(f"Unexpected base price on Antique product {slug}: {price}")
    image = urlsplit(IMAGE.search(panel)[1]).path
    if not image.startswith("/assets/") or not (out / image[1:]).is_file():
        raise ValueError(f"Missing Antique product photo: {slug}")
    model = MODEL.search(panel)
    alternate = plain(model[1]) if model else ""
    if not alternate:
        for raw in SCHEMA.findall(document):
            data = json.loads(raw)
            if isinstance(data, dict) and data.get("@type") == "Product":
                alternate = data.get("alternateName", "")
                break
    return name, alternate, price, image


def product_card(out, slug, first=False):
    name, model, price, photo = product(out, slug)
    unavailable = slug in OUT_OF_STOCK and OUT_OF_STOCK[slug] is None
    status = f'<span class="stock-card-badge">{LABEL}</span>' if unavailable else ""
    classes = "hero mixer-product" + (" stock-card-mark" if unavailable else "")
    priority = 'fetchpriority="high"' if first else 'loading="lazy"'
    subtitle = f'<small><bdi lang="en" dir="ltr">{escape(model)}</bdi></small>' if model else ""
    fixed = '<small class="antique-final-note">سعر نهائي</small>' if slug in CLEARANCE else ""
    return (
        f'<a class="{classes}" href="/{slug}/">{status}<img width="790" height="988" '
        f'src="{photo}" alt="{escape(name, quote=True)}" decoding="async" {priority}>'
        f'<div class="mixer-product-copy"><strong>{escape(name)}</strong>{subtitle}{fixed}'
        f' <span class="basin-card-price" dir="ltr">{price}</span></div></a>'
    )


def publish_antique_collection(out):
    start = out / "collections" / "index.html"
    original = start.read_text(encoding="utf-8")
    path = out / ROUTE.strip("/") / "index.html"
    if path.exists() or original.count(DIVIDER) != 1:
        raise ValueError("Unexpected Antique destination or Collections divider")
    cover = product(out, "basin-c-037")[-1]
    css = asset(out, "antique-collection.css", CSS.encode())
    tag = f'<link rel="stylesheet" href="{css}">'
    strip = (
        f'<a class="antique-collection-strip" href="{ROUTE}"><span class="antique-collection-thumb">'
        f'<img src="{cover}" alt="" width="44" height="44" decoding="async"></span>'
        '<span class="antique-collection-title"><strong>آنتيك</strong><small lang="en" dir="ltr">ANTIQUE</small></span>'
        '<svg aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.25">'
        '<path d="M16 10H4m5-5-5 5 5 5" stroke-linecap="round" stroke-linejoin="round"></path></svg></a>'
    )

    def add_index_item(match):
        data = json.loads(match[1])
        if not isinstance(data, dict) or data.get("@type") != "CollectionPage":
            return match[0]
        listing = data["mainEntity"]
        items = listing["itemListElement"]
        insert = next(i for i, item in enumerate(items, 1) if item["url"] == BASE + "/encastre/")
        items.insert(insert, {"@type": "ListItem", "url": URL})
        for i, item in enumerate(items, 1):
            item["position"] = i
        listing["numberOfItems"] = len(items)
        return schema_block(data)

    updated = SCHEMA.sub(add_index_item, original.replace(DIVIDER, strip, 1))
    start.write_text(updated.replace("</head>", tag + "\n</head>", 1), encoding="utf-8")

    heading = ('<header class="cabinet-heading"><h1 data-screen-heading>آنتيك</h1>'
               '<p lang="en" dir="ltr">Antique Collection</p></header>')
    regular = "".join(product_card(out, name, first=i == 0) for i, name in enumerate(REGULAR))
    final = "".join(product_card(out, name) for name in CLEARANCE)
    panel = (
        '<section class="panel antique-showroom" id="collections">' + heading +
        '<p class="antique-caption">خطوط كلاسيكية وتفاصيل تستعيد روح القطع العتيقة، من المغسلة إلى المجلى.</p>'
        '<div class="cabinet-gallery">' + regular + '</div>'
        '<h2 class="antique-clearance-heading">آنتيك من التصفية</h2>'
        '<div class="cabinet-gallery" id="clearance">' + final + '</div></section>'
    )
    document, count = MARK.subn(lambda _: panel, original, count=1)
    if count != 1:
        raise ValueError("Missing standalone Collections panel")
    document = SCHEMA.sub("", document)
    document = document.replace(BASE + "/collections/", URL)
    document = document.replace("المجموعات | شركة سعد شيخ الحدادين", TITLE)
    document = document.replace("تصفّح مجموعات الأدوات الصحية في متجر شركة سعد شيخ الحدادين.", DESCRIPTION)
    document = document.replace("&quot;/collections/&quot;", f"&quot;{ROUTE}&quot;")
    document = document.replace("مشاركة المجموعات", "مشاركة مجموعة آنتيك")
    document = document.replace('id="back" href="/#home" aria-label="العودة للرئيسية"',
                                'id="back" href="/collections/" aria-label="العودة للمجموعات"')
    breadcrumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": title, "item": BASE + route}
        for i, (title, route) in enumerate((("الرئيسية", "/"), ("المجموعات", "/collections/"), ("آنتيك", ROUTE)), 1)
    ]}
    # Use the same non-overlapping product-card layout as the original catalogues.
    layout = re.search(r'<link rel="stylesheet" href="/assets/catalog-card-layout-[a-f0-9]+\.css">',
                       (out / "basin-mixers/tall/index.html").read_text(encoding="utf-8"))[0]
    document = document.replace("</head>", layout + tag + schema_block(collection_schema(REGULAR + CLEARANCE))
                                + schema_block(breadcrumbs) + "\n</head>", 1)
    path.parent.mkdir()
    path.write_text(document, encoding="utf-8")
    return_script = asset(out, "antique-collection-return.js", RETURN_JS.encode())
    for slug in REGULAR + CLEARANCE:
        existing = out / slug / "index.html"
        html = existing.read_text(encoding="utf-8")
        hook = re.search(r'<script defer src="/assets/store-back-[a-f0-9]+\.js"></script>', html)
        if not hook:
            raise ValueError(f"Missing storefront back script: {slug}")
        html = html[:hook.end()] + f'\n<script defer src="{return_script}"></script>' + html[hook.end():]
        existing.write_text(html, encoding="utf-8")
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = out / "sitemap.xml"
    tree = ET.parse(sitemap)
    ET.SubElement(ET.SubElement(tree.getroot(), f"{{{ns}}}url"), f"{{{ns}}}loc").text = URL
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
