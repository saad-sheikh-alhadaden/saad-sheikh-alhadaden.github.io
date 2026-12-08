"""Publish coordinated mixer families without changing the sale unit of their pieces."""

from html import escape
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from goccia_products import BASE, CATALOG, TEAM, dump, get_panel, personalize_head, replace_once, schema_tag
from home_showcase import asset

MEDIA = Path(__file__).with_name("mixer-sets")
COLLECTION = "/mixer-sets/"
FAMILY = "/mixer-sets/eurocube/"
FAMILY_NAME = "طقم يورو كيوب"
FINISH = "CHROME"
PRICE = 75
WARRANTY = "كفالة 5 سنوات على جميع موديلات القسم، مع تبديل خلال أول سنتين."
DESCRIPTION = (
    "أربع خلاطات بتصميم موحّد يجمع خطوطاً مستقيمة وزوايا مربّعة وفتحة مميّزة بالمقبض، بلون كروم لامع. "
    "التصميم مستوحى من GROHE Eurocube."
)
PIECES = (
    ("bath", "خلاط بانيو", "Eurocube Bath Mixer", "خلاط بانيو جداري من مجموعة يورو كيوب، بمقبض هندسي ومصب مستقيم بلون كروم لامع."),
    ("bidet", "خلاط تواليت", "Eurocube Bidet Mixer", "خلاط تواليت جداري من مجموعة يورو كيوب، بجسم مستطيل ومقبض هندسي بلون كروم لامع."),
    ("basin", "خلاط مغسلة MINI", "Eurocube Basin Mixer", "خلاط مغسلة MINI من مجموعة يورو كيوب. جسم هندسي ومصب مستقيم بلون كروم لامع."),
    ("kitchen", "خلاط مجلى MINI", "Eurocube Kitchen Mixer", "خلاط مجلى MINI من مجموعة يورو كيوب، بتصميم شكّ ورقبة مربّعة بلون كروم لامع."),
)

CSS = """
.mixer-set-heading{padding:1.55rem 1rem 1rem;text-align:center}
.mixer-set-heading h1{margin:0 0 .4rem;color:#fcf1e0;font-size:clamp(1.5rem,5.6vw,2.1rem)}
.mixer-set-kicker{display:block;color:#dbb68c;font-size:.95rem;margin-bottom:.6rem}
.mixer-set-summary{max-width:62ch;margin:.5rem auto;color:#d9c6af;line-height:1.65}
.mixer-set-grid{margin:0 auto 1.5rem;max-width:820px;padding:0 14px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;align-items:stretch}
.mixer-set-card{display:flex;flex-direction:column;min-width:0;overflow:hidden;border:1px solid #816448;border-radius:13px;
 background:#251d16;color:#fbecdc;text-decoration:none}
.mixer-set-card:focus-visible{outline:2px solid #efcfa5;outline-offset:3px}
.mixer-set-card img{display:block;width:100%;height:auto;aspect-ratio:790/988;object-fit:cover}
.mixer-set-card .mixer-product-copy{display:grid;gap:4px;padding:.7rem .75rem;line-height:1.4;margin:0;text-align:start}
.mixer-set-card strong{font-size:clamp(.85rem,3.8vw,1.12rem)}
.mixer-set-card small{color:#d7ba99;font-size:.73rem}
.mixer-set-card .mixer-set-price{color:#f1d0a6;font-weight:650;font-size:.85rem}
.mixer-set-grid--index .mixer-set-card{max-width:290px;width:100%;grid-column:1/-1;justify-self:center}
.mixer-set-finish-label{color:#725637;margin:.55rem 0 .75rem;font-size:.9rem}
.mixer-set-finish-label bdi{margin-inline-start:.35rem;font-weight:700}
.mixer-set-rejoin{margin:1rem 0 0;font-size:.87rem}
.mixer-set-rejoin a{text-underline-offset:.2em}
.mixer-set-card .mixer-set-origin{color:#e2c29d;letter-spacing:.035em;text-align:start}
.mixer-set-warranty{max-width:62ch;margin:.7rem auto 1.2rem;padding:0 1rem;text-align:center;color:#dbb68c;font-size:.88rem;line-height:1.55}
.product-copy .mixer-set-warranty,.mixer-set-warranty--product{margin:1rem 0 0;padding:.75rem 0 0;text-align:start;color:#725637;border-top:1px solid #c8ae8a}
"""


def write(out, route, html):
    folder = out / route.strip("/")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(html, encoding="utf-8")


def breadcrumbs(items):
    return schema_tag({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": BASE + route}
        for i, (label, route) in enumerate((("الرئيسية", "/"), ("أطقم خلاطات", COLLECTION), *items), 1)
    ]})


def card(route, photo, title, caption, price=None):
    if price is None:
        cost = ""
    else:
        cost = f'<span class="mixer-set-price"><bdi dir="ltr">${price}</bdi> <small>للقطعة</small></span>'
    return (
        f'<a class="mixer-set-card mixer-product" href="{route}"><img width="790" height="988" '
        f'src="{photo}" alt="{escape(title)}" loading="lazy" decoding="async">'
        f'<div class="mixer-product-copy"><strong>{escape(title)}</strong>{caption}{cost}</div></a>'
    )


def install_mixer_sets(out):
    photos = {key: asset(out, f"eurocube-{key}.webp", (MEDIA / f"eurocube-{key}.webp").read_bytes())
              for key, *_ in PIECES}
    style = asset(out, "saad-mixer-sets.css", CSS.encode())
    template = (out / "basin-ch-030/index.html").read_text()
    listing_shell = (out / "clearance/index.html").read_text()
    original_catalog, = CATALOG.findall(template)
    main = (out / original_catalog.lstrip("/")).read_text()
    panel_template = get_panel(template, "basin-ch-030")
    listing_panel = get_panel(listing_shell, "clearance")
    cover = photos["bath"]
    share, records, cards, product_paths = {}, {}, [], []

    def enhance(document, back_href):
        document = replace_once(document, '<meta charset="utf-8">',
                                f'<meta charset="utf-8">\n<link rel="stylesheet" href="{style}">')
        document = re.sub(r'<script defer src="/assets/(?:basin-list-navigation|saad-clearance-filter)-[a-f0-9]+\.js"></script>\n?', "", document)
        document = re.sub(r'(<a\b[^>]*\bid="back"[^>]*\bhref=")[^"]+"',
                          lambda m: m[1]+back_href+'"', document, count=1)
        return re.sub(r'(<meta (?:name|property)="twitter:title" content=")[^"]*"',
                      lambda m: m[1]+escape(re.search(r'<title>(.*?)</title>',document,re.S)[1],quote=True)+'"',
                      document, count=1)

    for i, (key, label, english, description) in enumerate(PIECES):
        slug = f"eurocube-{key}-mixer"
        path = f"/{slug}/"
        product_paths.append(path)
        title = f"{label} يورو كيوب"
        photo = photos[key]
        full_desc = description
        records[slug] = {
            "name": title, "listLabel": f"{title} · {english}", "listPath": path,
            "listOrder": 68 + i/10, "search": f"{title} {english} كروم Chrome طقم خلاطات",
            "category": "mixer-sets", "price": PRICE, "prices": {FINISH: PRICE}, "defaultColor": FINISH,
            "images": {FINISH: photo}, "favoriteKey": f"saad-{slug}-favorite",
        }
        share[slug] = {"path": path, "title": f"{title} | {TEAM}", "label": "مشاركة المنتج"}
        cards.append(card(path, photo, label, f'<small><bdi lang="en" dir="ltr">{english}</bdi></small>', PRICE))
        updated = replace_once(panel_template, 'id="basin-ch-030" data-basin-height-parent="/basin-mixers/short/"',
                               f'id="{slug}" data-basin-height-parent="{FAMILY}"')
        updated, count = re.subn(r'<img\b[^>]*fetchpriority="high">', lambda _:
                               f'<img width="790" height="988" src="{photo}" alt="{escape(title)} · كروم" decoding="async" fetchpriority="high">',
                               updated, count=1)
        if count != 1:
            raise ValueError(f"Missing cover {slug}")
        updated = re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)', lambda m:m[1]+
            f'<button type="button" data-gallery-color="{FINISH}" data-gallery-src="{photo}" data-width="790" data-height="988" '
            f'aria-label="{escape(title)} · كروم" aria-pressed="true"><img width="790" height="988" src="{photo}" '
            'alt="" loading="lazy" decoding="async"></button>'+m[2], updated, count=1, flags=re.S)
        updated = re.sub(r'<p class="category">.*?</p>', f'<p class="category"><a href="{FAMILY}">{FAMILY_NAME}</a></p>', updated, count=1, flags=re.S)
        updated = re.sub(r'(<h1 data-screen-heading>).*?</h1>', lambda m:m[1]+escape(title)+'</h1>', updated, count=1, flags=re.S)
        updated = re.sub(r'(<p class="product-model-name"[^>]*><bdi[^>]*>).*?</bdi>', lambda m:m[1]+escape(english)+'</bdi>', updated, count=1, flags=re.S)
        updated = re.sub(r'(aria-label="إضافة )[^"]+(")', lambda m:m[1]+escape(title)+" إلى المفضّلة"+m[2], updated, count=1)
        updated = re.sub(r'<p class="price-tag">.*?</p>', lambda _: f'<p class="price-tag">${PRICE}</p>', updated, count=1, flags=re.S)
        updated = re.sub(r'(<button class="action" data-add-cart[^>]*>).*?</button>', lambda m:
                         f'{m[1]}أضف إلى السلة · ${PRICE}</button>', updated, count=1, flags=re.S)
        updated = re.sub(r'<p class="product-description">.*?</p>', lambda _:
                         f'<p class="product-description">{escape(full_desc)}</p>'
                         f'<p class="mixer-set-rejoin"><a href="{FAMILY}">شاهد بقية قطع {FAMILY_NAME}</a></p>'
                         f'<p class="mixer-set-warranty mixer-set-warranty--product">{escape(WARRANTY)}</p>', updated, count=1, flags=re.S)
        updated = re.sub(r'<(?:div|aside) class="warranty basin-warranty"[^>]*>.*?</(?:div|aside)>', "", updated, flags=re.S)
        finish = f'<p class="mixer-set-finish-label">اللون: <bdi lang="en" dir="ltr">{FINISH}</bdi></p>'
        updated, count = re.subn(r'<div class="basin-batch-colors[^"]*">.*?</div></div>', lambda _:finish, updated, count=1, flags=re.S)
        if count != 1 or 'basin-warranty' in updated:
            raise ValueError(f"Unexpected inherited product details in {slug}")
        schema = {
            "@type": "Product", "url": BASE + path, "name": title, "alternateName": english,
            "description": full_desc, "sku": slug, "color": "Chrome", "image": [BASE + photo],
            "offers": {"@type": "Offer", "url": BASE + path, "price": PRICE, "priceCurrency": "USD"},
        }
        schemas = schema_tag(schema).replace('<script type=', '<script id="store-product-schema" type=', 1)
        schemas += breadcrumbs(((FAMILY_NAME,FAMILY),(title,path)))
        doc = personalize_head(replace_once(template, panel_template, updated), path, f"{title} | {TEAM}",
                               full_desc, schemas, photo)
        write(out, path, enhance(doc, FAMILY))

    for route, slug, name, subtitle, description, body, crumbs, back in (
        (COLLECTION, "mixer-sets", "أطقم خلاطات", "من علامات أخرى", "أطقم خلاطات من علامات أخرى في متجر سعد. تصفّح طقم يورو كيوب الكروم واختَر القطعة.",
         '<div class="mixer-set-grid mixer-set-grid--index">' + card(FAMILY, cover, FAMILY_NAME, '<small>كروم · 4 قطع</small><small class="mixer-set-origin" lang="en" dir="ltr">Made in China</small>') + '</div>', (), "/collections/"),
        (FAMILY, "eurocube-set", FAMILY_NAME, "كروم · 4 قطع", DESCRIPTION,
         '<p class="mixer-set-summary">السعر موحّد للقطع الأربع. اختر القطعة لعرض تفاصيلها وإضافتها إلى السلة.</p>'
         '<div class="mixer-set-grid">' + "".join(cards) + '</div>', ((FAMILY_NAME,FAMILY),), COLLECTION),
    ):
        panel = (f'<section class="panel" id="{slug}"><header class="mixer-set-heading">'
                 f'<h1 data-screen-heading>{name}</h1><span class="mixer-set-kicker">{subtitle}</span>'
                 + (f'<p class="mixer-set-summary">{escape(description)}</p>' if route == FAMILY else "")
                 + f'</header>{body}<p class="mixer-set-warranty">{escape(WARRANTY)}</p></section>')
        item_paths = product_paths if route == FAMILY else [FAMILY]
        schemas = schema_tag({"@type": "CollectionPage", "url": BASE + route, "name": name, "description": description,
            "mainEntity": {"@type":"ItemList", "itemListElement": [
                {"@type":"ListItem","position":i,"url":BASE+path} for i,path in enumerate(item_paths,1)]}}) + breadcrumbs(crumbs)
        doc = personalize_head(replace_once(listing_shell, listing_panel, panel), route, f"{name} | {TEAM}", description, schemas, cover)
        # Match the section IDs used by the shared storefront router and share button.
        doc = re.sub(r'data-screen="[^"]+"', f'data-screen="{slug}"', doc, count=1)
        write(out, route, enhance(doc, back))
        share[slug] = {"path":route,"title":f"{name} | {TEAM}","label":"مشاركة المجموعة"}

    main = replace_once(main, "const products = {", "const products = {" +
                        "".join(f'\n  "{slug}": {dump(record)},' for slug, record in records.items()))
    main = replace_once(main, 'const categoryScreens = new Set([', 'const categoryScreens = new Set(["mixer-sets", "eurocube-set", ')
    main = replace_once(main, '  back.setAttribute("aria-label", parent ===',
                        '  if (active === "mixer-sets") back.href = "/collections/";\n'
                        '  if (active === "eurocube-set") back.href = "/mixer-sets/";\n'
                        '  if (active.startsWith("eurocube-") && active !== "eurocube-set") back.href = "/mixer-sets/eurocube/";\n'
                        '  back.setAttribute("aria-label", parent ===')
    latest = asset(out,"storefront-catalog.js",main.encode())
    share_entries = escape(dump(share)[1:-1], quote=True)
    for page in out.rglob("index.html"):
        original = page.read_text()
        if CATALOG.search(original) and original_catalog in original:
            page.write_text(original.replace(original_catalog,latest).replace('data-share-pages="{',
                                                                              'data-share-pages="{'+share_entries+',',1))
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap=out/"sitemap.xml"
    tree=ET.parse(sitemap)
    for route in [COLLECTION,FAMILY,*product_paths]:
        ET.SubElement(ET.SubElement(tree.getroot(),f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+route
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
