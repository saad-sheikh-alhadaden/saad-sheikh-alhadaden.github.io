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
    "antique-wall-c901", "antique-wall-c902", "antique-toilet-c400",
    "antique-shattaf", "antique-angle-valve", "toki-basin-tap",
    "basin-c-037", "antique", "basin-antique-05", "basin-antique-06",
    "basin-antique-07", "basin-antique-01", "basin-antique-02", "basin-antique-03",
    "basin-antique-04", "antique-3in1-kitchen-mixer", "basin-cascade",
    "pop-up-basin-drain/bronze",
    "w16-decorative-vessel-basin", "w17-decorative-vessel-basin",
    "floor-toilet-st-607", "wall-toilet-antique-arabesque",
    "ottoman-hammam-basin", "st-122dg",
)
CLEARANCE = ("clearance-antique-bath-bronze", "clearance-fn-91822h")

SHATTAF = "antique-shattaf"
VALVE = "antique-angle-valve"
MIXER = "antique-toilet-c400"
POPUP = "pop-up-basin-drain"
BRONZE_VARIANT = f"{POPUP}/bronze"
PRODUCT_HEADINGS = {
    BRONZE_VARIANT: ("صبّاب مغسلة", "POP-UP · BRONZE"),
    "w16-decorative-vessel-basin": ("جرن مغسلة ديكور W16", "Light Emperador"),
    "w17-decorative-vessel-basin": ("جرن مغسلة ديكور W17", "Chinoiserie"),
    "floor-toilet-st-607": ("تواليت أرضي أرابيسك آنتيك", "Floor Toilet Arabesque · S.T 607"),
    "st-122dg": ("خلاط مغسلة دفن S.T 122FG", "Brushed Gold"),
}
WARRANTY_TITLE = "كفالة SAAD الذهبية"
WARRANTY_TERM = "خمس سنوات من الكفالة، تشمل التبديل خلال أول سنتين."
WARRANTY_CSS = """
.antique-gold-warranty {display:grid;gap:4px;margin:1.2rem 0 .2rem;padding:.8rem 1rem;border-block-start:1px solid #ad8b536b;}
.antique-gold-warranty strong {font-size:1rem;color:#785321;}
.antique-gold-warranty span {font-size:.875rem;line-height:1.55;}
.antique-showroom .antique-collection-warranty {margin:.75rem auto 1.15rem;text-align:center;color:#e3c598;font-size:.81rem;line-height:1.55;}
#pop-up-basin-drain .antique-gold-warranty--bronze {display:none;}
#pop-up-basin-drain:has(button[data-color="BRONZE"][aria-pressed="true"]) .antique-gold-warranty--bronze {display:grid;}
"""

RELATED = {
    SHATTAF: (("خط ماء واحد", VALVE), ("خطّان: بارد وساخن", MIXER)),
    VALVE: (("الشطّاف المطابق", SHATTAF),),
    MIXER: (("الشطّاف المطابق", SHATTAF),),
}
RELATED_STYLE = """
.antique-options {box-sizing:border-box;margin:0;padding:0 16px 14px;min-width:0;background:#f3eee4;color:#292119;}
.antique-options__heading {display:flex;align-items:baseline;justify-content:space-between;gap:8px;
margin:0 0 .45rem;border-block-start:1px solid #a68b6659;padding-top:.65rem;}
.antique-options__heading h2 {margin:0;font:650 .83rem/1.35 system-ui;color:#5e4628;}
.antique-options__heading small {font-size:.66rem;color:#6b5945;}
.antique-options__choices {display:flex;gap:8px;align-items:stretch;}
.antique-options__card {display:grid;grid-template-columns:46px minmax(0,1fr);align-items:center;gap:6px;max-width:210px;
min-width:0;flex:1;padding:5px;border:1px solid #ad8b5373;border-radius:10px;text-decoration:none;color:inherit;background:#f8f3e8;}
.antique-options__card:hover,.antique-options__card:focus-visible {border-color:#8e6633;background:#eee3cf;}
.antique-options__card:focus-visible {outline:2px solid #8e6633;outline-offset:2px;}
.antique-options__card img {width:46px;height:58px;object-fit:cover;border-radius:6px;display:block;}
.antique-options__copy {display:grid;gap:3px;min-width:0;}
.antique-options__copy strong {font:650 .71rem/1.35 system-ui;overflow-wrap:anywhere;}
.antique-options__copy small {font-size:.65rem;line-height:1.3;color:#704d24;}
@media (max-width:355px) {.antique-options__card{grid-template-columns:37px minmax(0,1fr);}
.antique-options__card img{width:37px;height:47px;}.antique-options{padding-inline:10px;}}
"""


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
  if (previous.origin !== location.origin) return;
  const fromAntique = previous.pathname === "/antique-collection/";
  const fromFittings = previous.pathname === "/bathroom-fittings/" &&
    ["/antique-shattaf/", "/antique-angle-valve/"].includes(location.pathname);
  if (!fromAntique && !fromFittings) return;
  const sync = () => {
    back.href = previous.pathname;
    back.setAttribute("aria-label", fromAntique ? "العودة لآنتيك" : "العودة لملحقات الحمّام");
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
    panel = get_panel(document, POPUP if slug == BRONZE_VARIANT else slug)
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
    if slug in PRODUCT_HEADINGS:
        name, alternate = PRODUCT_HEADINGS[slug]
    return name, alternate, price, image


def product_card(out, slug, first=False):
    name, model, price, photo = product(out, slug)
    if slug == "antique":
        from antique_mixer_media import publish as antique_photo
        photo = antique_photo(out, "cover")
    unavailable = slug in OUT_OF_STOCK and OUT_OF_STOCK[slug] is None
    status = f'<span class="stock-card-badge">{LABEL}</span>' if unavailable else ""
    classes = "hero mixer-product" + (" stock-card-mark" if unavailable else "")
    priority = 'fetchpriority="high"' if first else 'loading="lazy"'
    subtitle = f'<small><bdi lang="en" dir="ltr">{escape(model)}</bdi></small>' if model else ""
    fixed = '<small class="antique-final-note">سعر نهائي</small>' if slug in CLEARANCE else ""
    if slug == "toki-basin-tap":
        fixed = '<small class="antique-final-note">السعر للحنفية الواحدة</small>'
    return (
        f'<a class="{classes}" href="/{slug}/">{status}<img width="790" height="988" '
        f'src="{photo}" alt="{escape(name, quote=True)}" decoding="async" {priority}>'
        f'<div class="mixer-product-copy"><strong>{escape(name)}</strong>{subtitle}{fixed}'
        f' <span class="basin-card-price" dir="ltr">{price}</span></div></a>'
    )


def publish_antique_fitting_cards(out):
    page = out / "bathroom-fittings/index.html"
    document = page.read_text(encoding="utf-8")
    panel = get_panel(document, "bathroom-fittings")
    # Keep the existing outer grids unchanged; only the sprayer row gets three columns.
    def existing_card(slug):
        pattern = rf'<a\b[^>]*href="/{slug}/"[^>]*>.*?</a>'
        card, = re.findall(pattern, panel, re.S)
        return card
    cube = existing_card("toilet-shattaf-cube")
    round_card = existing_card("toilet-shattaf-round")
    opening = '<div class="cabinet-gallery">'
    adjacent = opening + cube + round_card
    if panel.count(adjacent) != 1:
        raise ValueError("Expected adjacent Cube and Round sprayer cards at the start of their row")
    updated = panel.replace(adjacent, '<div class="cabinet-gallery drain-row antique-shattaf-row">' +
                            cube + product_card(out, SHATTAF) + round_card + '</div>' + opening, 1)
    cube_valve = existing_card("cube-angle-valve")
    popup = existing_card("pop-up-basin-drain")
    if updated.count(cube_valve + popup) != 1:
        raise ValueError("Expected CUBE valve before pop-up drain")
    updated = updated.replace(cube_valve + popup, cube_valve + product_card(out, VALVE) + popup, 1)
    document = document.replace(panel, updated, 1)

    def update_list(match):
        data = json.loads(match[1])
        if not isinstance(data, dict) or data.get("@type") != "CollectionPage":
            return match[0]
        listing = data["mainEntity"]
        items = listing["itemListElement"]
        for anchor, slug in (("toilet-shattaf-cube", SHATTAF), ("cube-angle-valve", VALVE)):
            index = next(i for i, item in enumerate(items) if urlsplit(item["url"]).path == f"/{anchor}/")
            items.insert(index + 1, {"@type": "ListItem", "url": BASE + f"/{slug}/",
                                     "name": product(out, slug)[0]})
        for i, item in enumerate(items, 1):
            item["position"] = i
        listing["numberOfItems"] = len(items)
        return schema_block(data)

    page.write_text(SCHEMA.sub(update_list, document), encoding="utf-8")


def related_markup(out, slug):
    heading = "التوصيل حسب التمديدات" if slug == SHATTAF else "يناسب هالقطعة"
    entries = []
    for label, target in RELATED[slug]:
        name, _, _, photo = product(out, target)
        entries.append(f'<a class="antique-options__card" href="/{target}/">'
                       f'<img src="{photo}" alt="" width="46" height="58" loading="lazy" decoding="async">'
                       f'<span class="antique-options__copy"><strong>{escape(name)}</strong>'
                       f'<small>{escape(label)}</small></span></a>')
    return (f'<aside class="antique-options" aria-label="{heading}"><div class="antique-options__heading">'
            f'<h2>{heading}</h2><small>تُباع منفصلة</small></div>'
            '<div class="antique-options__choices">' + "".join(entries) + '</div></aside>')


def attach_stylesheet(document, css):
    tag = f'<link rel="stylesheet" href="{css}">'
    if "</head>" in document:
        return document.replace("</head>", tag + "\n</head>", 1)
    # Older standalone product shells have an implicit HTML head.
    updated, count = re.subn(r'(<meta charset="utf-8"[^>]*>)', lambda m:m[1]+"\n"+tag,
                             document, count=1)
    if count != 1:
        raise ValueError(f"Missing head anchor for {css}")
    return updated


def add_warranty(document, slug, css):
    detail = get_panel(document, slug)
    # Retain specific existing finish warranties; replace only general warranty blocks,
    # leaving product descriptions, controls and documented conditions untouched.
    simple = re.compile(r'<(?:div|p) class="(?:warranty|velato-warranty)(?: basin-warranty)?"[^>]*>[^<]*(?:<(?!/?(?:div|p)\b)[^>]+>[^<]*)*</(?:div|p)>')
    terms = [WARRANTY_TERM]
    def keep_or_replace(match):
        words = plain(match[0])
        if "كفالة" not in words or not ("تبديل" in words or "استبدال" in words):
            return match[0]
        if "فوري" in words:
            terms[0] = terms[0].replace("التبديل خلال", "التبديل الفوري خلال")
        if "صيانة" in words and len(terms) == 1:
            terms.append("وتستمر الصيانة خلال السنوات الثلاث التالية.")
        return ""
    detail_with_warranty = simple.sub(keep_or_replace, detail)
    extra = ' antique-gold-warranty--bronze' if slug == POPUP else ''
    warranty = (f'<aside class="antique-gold-warranty{extra}" aria-label="{WARRANTY_TITLE}">'
                f'<strong>{WARRANTY_TITLE}</strong><span>{" ".join(terms)}</span></aside>')
    # Insert inside the product-info column, after the buying controls and description.
    opening = re.search(r'<div\b[^>]*class="[^"]*\bproduct-info\b[^"]*"[^>]*>', detail_with_warranty)
    if not opening:
        raise ValueError(f"Missing product-info for Antique warranty: {slug}")
    depth = 1
    for match in re.finditer(r'<(/?)div\b[^>]*>', detail_with_warranty[opening.end():]):
        depth += -1 if match[1] else 1
        if not depth:
            offset = opening.end() + match.start()
            updated = detail_with_warranty[:offset] + warranty + detail_with_warranty[offset:]
            return attach_stylesheet(document.replace(detail, updated, 1), css)
    raise ValueError(f"Missing product-info end for Antique warranty: {slug}")


def publish_antique_collection(out):
    start = out / "collections" / "index.html"
    original = start.read_text(encoding="utf-8")
    path = out / ROUTE.strip("/") / "index.html"
    if path.exists() or original.count(DIVIDER) != 1:
        raise ValueError("Unexpected Antique destination or Collections divider")
    cover = product(out, "basin-c-037")[-1]
    css = asset(out, "antique-collection.css", CSS.encode())
    tag = f'<link rel="stylesheet" href="{css}">'
    warranty_css = asset(out, "antique-warranty.css", WARRANTY_CSS.encode())
    warranty_tag = f'<link rel="stylesheet" href="{warranty_css}">'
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
        f'<p class="antique-collection-warranty">{WARRANTY_TITLE} · 5 سنوات، مع التبديل في أول سنتين</p>'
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
    document = document.replace("</head>", layout + tag + warranty_tag + schema_block(collection_schema(REGULAR + CLEARANCE))
                                + schema_block(breadcrumbs) + "\n</head>", 1)
    path.parent.mkdir()
    path.write_text(document, encoding="utf-8")
    publish_antique_fitting_cards(out)
    related_css = asset(out, "antique-related.css", RELATED_STYLE.encode())
    return_script = asset(out, "antique-collection-return.js", RETURN_JS.encode())
    for slug in REGULAR + CLEARANCE:
        # Cross-listed decorative basins retain their existing product pages and terms.
        if slug in ("w16-decorative-vessel-basin", "w17-decorative-vessel-basin"):
            continue
        existing = out / slug / "index.html"
        html = existing.read_text(encoding="utf-8")
        hook = re.search(r'<script defer src="/assets/store-back-[a-f0-9]+\.js"></script>', html)
        if not hook:
            raise ValueError(f"Missing storefront back script: {slug}")
        html = html[:hook.end()] + f'\n<script defer src="{return_script}"></script>' + html[hook.end():]
        panel_slug = POPUP if slug == BRONZE_VARIANT else slug
        if slug in RELATED:
            detail = get_panel(html, slug)
            insertion = '<div class="product-info">'
            if detail.count(insertion) != 1:
                raise ValueError(f"Missing Antique photo area: {slug}")
            html = html.replace(detail, detail.replace(insertion, related_markup(out, slug) + insertion, 1), 1)
            html = attach_stylesheet(html, related_css)
        html = add_warranty(html, panel_slug, warranty_css)
        existing.write_text(html, encoding="utf-8")
    # Show the same warranty if Bronze is chosen on the canonical POP-UP
    # or via the existing alternate-finish entry points.
    for route in (POPUP, f"{POPUP}/gray", f"{POPUP}/brushed-gold"):
        variant = out / route / "index.html"
        variant.write_text(add_warranty(variant.read_text(encoding="utf-8"), POPUP, warranty_css), encoding="utf-8")
    # Include the Bronze image on the original product's image map, not a second SKU.
    image_map = out / "product-images.xml"
    tree = ET.parse(image_map)
    ns_img = "http://www.google.com/schemas/sitemap-image/1.1"
    ns_url = "http://www.sitemaps.org/schemas/sitemap/0.9"
    for entry in tree.getroot():
        if entry.findtext(f"{{{ns_url}}}loc") == BASE + f"/{POPUP}/":
            photo = BASE + product(out, BRONZE_VARIANT)[-1]
            if photo not in {i.findtext(f"{{{ns_img}}}loc") for i in entry.findall(f"{{{ns_img}}}image")}:
                ET.SubElement(ET.SubElement(entry, f"{{{ns_img}}}image"), f"{{{ns_img}}}loc").text = photo
                ET.register_namespace("", ns_url)
                ET.register_namespace("image", ns_img)
                tree.write(image_map, encoding="utf-8", xml_declaration=True)
            break
    else:
        raise ValueError("Missing canonical POP-UP image sitemap entry")
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = out / "sitemap.xml"
    tree = ET.parse(sitemap)
    ET.SubElement(ET.SubElement(tree.getroot(), f"{{{ns}}}url"), f"{{{ns}}}loc").text = URL
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
