"""Add Curva, a black Italian basin mixer, to the luxury mixer collection."""
from html import escape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from goccia_products import personalize_head, schema_tag
from home_showcase import asset
from meccanica_product import BASE, CATALOG, TEAM, SCHEMA, dump, replace_once

AR = "خلاط مغسلة كورفا"
EN = "Curva"
SLUG = "curva"
ROUTE = f"/{SLUG}/"
ANCHOR = "/tall-cobra/"
DESCRIPTION = ("خلاط مغسلة إيطالي باللون الأسود. انحناء مزدوج يرسم خطّ الفوّهة، "
               "ومقبض منحني بيكمّل نفس الخطّ.")
PRICE = 240
FINISH = "BLACK"
LABELS = (f"{AR} · أسود · الغلاف", f"{AR} · أسود · لقطة جانبية",
          f"{AR} · أسود · لقطة علوية")
CARD = re.compile(r'<a class="hero mixer-product" href="/tall-cobra/">.*?</a>', re.S)
PANEL = re.compile(r'<section id="cobra-classic">.*?</section>', re.S)


def install_curva(out):
    listing_path = out / "mixers/index.html"
    listing_html = listing_path.read_text(encoding="utf-8")
    if len(CARD.findall(listing_html)) != 1 or f'href="{ROUTE}"' in listing_html:
        raise ValueError("Expected one Tall Cobra card and no existing Curva card")
    photos = [asset(out, f"{SLUG}-{i}.webp",
                    (Path(__file__).with_name(SLUG) / f"{i}.webp").read_bytes())
              for i in (1, 2, 3)]
    cover = photos[0]
    start = (out / "cobra/index.html").read_text()
    catalog_path, = CATALOG.findall(start)
    source = (out / catalog_path.lstrip("/")).read_text()
    match, = re.finditer(r'^  "tall-cobra": \{[^\n]*\},\n', source, re.M)
    position = float(re.search(r'"listOrder":\s*(\d+(?:\.\d+)?)', match[0])[1]) + .25
    info = {"listOrder": position, "listPath": ROUTE, "listLabel": f"{AR} · {EN}",
            "name": f"{EN} · {AR}", "search": f"{AR} {EN} إيطالي صنع في إيطاليا Italy أسود BLACK 240",
            "price": PRICE, "defaultColor": FINISH, "images": {FINISH: cover},
            "favoriteKey": "saad-curva-favorite"}
    source = source[:match.end()] + f'  "{SLUG}": {dump(info)},\n' + source[match.end():]
    new_catalog = asset(out, "storefront-catalog.js", source.encode())

    card = (f'<a class="hero mixer-product" href="{ROUTE}">'
            f'<img width="790" height="988" src="{cover}" alt="{LABELS[0]}" decoding="async" loading="lazy">'
            f'<div class="mixer-product-copy"><strong>{AR}</strong>'
            f'<small><bdi lang="en" dir="ltr">{EN}</bdi></small> '
            f'<small><bdi lang="en" dir="ltr">Made in Italy 🇮🇹</bdi></small> <span dir="ltr">${PRICE}</span></div></a>')

    def collection_schema(m):
        node = json.loads(m[2])
        if node.get("@type") != "CollectionPage" or node.get("url") != BASE + "/mixers/":
            return m[0]
        listing = node["mainEntity"]
        entries = listing["itemListElement"]
        ix, = [i for i, item in enumerate(entries) if item["url"] == BASE + ANCHOR]
        entries.insert(ix + 1, {"@type": "ListItem", "url": BASE + ROUTE})
        for i, item in enumerate(entries, 1):
            item["position"] = i
        listing["numberOfItems"] = len(entries)
        return m[1] + dump(node) + m[3]

    share = escape(dump({SLUG: {"path": ROUTE, "title": f"{AR} | {TEAM}",
                                    "label": "مشاركة المنتج"}})[1:-1], quote=True)

    def revise(document):
        document = document.replace(catalog_path, new_catalog)
        document = document.replace('data-share-pages="{', 'data-share-pages="{' + share + ',', 1)
        if CARD.search(document):
            document = CARD.sub(lambda m: m[0] + "\n      " + card, document)
            document = SCHEMA.sub(collection_schema, document)
        return document

    for page in out.rglob("index.html"):
        content = page.read_text()
        if CATALOG.search(content) and catalog_path in content:
            page.write_text(revise(content))

    original, = PANEL.findall(start)
    panel = original.replace('id="cobra-classic"', f'id="{SLUG}"')
    panel = replace_once(panel, 'width="840" height="840" src="/assets/cobra-gray.webp" alt="خلاط مغسلة كوبرا · رمادي"',
        f'width="790" height="988" src="{cover}" alt="{LABELS[0]}"')
    panel = panel.replace("خلاط مغسلة كوبرا", AR).replace("إضافة كوبرا", f"إضافة {EN}")
    panel = replace_once(panel, ">Cobra</bdi>", f">{EN}</bdi>")
    panel = replace_once(panel, '>Made in Italy</span>', '>Made in Italy 🇮🇹</span>')
    panel, n = re.subn(r'<div class="milano-price-row"><img class="milano-brand"[^>]*></div>',
                       "", panel)
    if n != 1:
        raise ValueError("Expected one inherited Milano logo to remove")
    panel = panel.replace("$250", f"${PRICE}")
    panel = re.sub(r'(<div class="options" aria-label="الألوان">).*?</div>',
        lambda m: m[1] + (f'<button type="button" class="option" data-color="{FINISH}" '
            f'style="--store-finish:#181818" data-photo-label="{LABELS[0]}" aria-pressed="true">'
            f'{FINISH}</button></div>'), panel, count=1, flags=re.S)
    thumbs = "".join(
        f'<button type="button" data-gallery-src="{path}" data-width="790" data-height="988" '
        f'aria-label="{label}" aria-pressed="{str(i == 0).lower()}"><img width="790" height="988" '
        f'src="{path}" alt="" loading="lazy" decoding="async"></button>'
        for i, (path, label) in enumerate(zip(photos, LABELS))
    )
    panel = replace_once(panel, '<div class="product-info">', '<div class="product-info">'
        f'<div class="product-gallery" role="group" aria-label="صور المنتج">{thumbs}</div>')
    panel = replace_once(panel, "</button>\n      </div>\n    </section>",
        f'</button><p class="product-description">{escape(DESCRIPTION)}</p>\n      </div>\n    </section>')

    schemas = schema_tag({"@type": "Product", "name": AR, "alternateName": EN,
        "description": DESCRIPTION, "url": BASE + ROUTE, "sku": SLUG,
        "color": FINISH,
        "countryOfOrigin": {"@type": "Country", "name": "Italy"},
        "image": [BASE + path for path in photos],
        "offers": {"@type": "Offer", "url": BASE + ROUTE, "price": PRICE, "priceCurrency": "USD"}})
    # Keep the existing runtime schema identifier, so live prices update without a duplicate Product.
    schemas = schemas.replace('<script type=', '<script id="store-product-schema" type=', 1)
    schemas += schema_tag({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": BASE + path}
        for i, (label, path) in enumerate((("الرئيسية", "/"), ("الخلاطات الفاخرة", "/mixers/"), (AR, ROUTE)), 1)
    ]})
    document = personalize_head(replace_once(start, original, panel), ROUTE,
        f"{AR} {EN} | {TEAM}", DESCRIPTION, schemas, cover)
    destination = out / SLUG / "index.html"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(revise(document))

    sitemap = out / "sitemap.xml"
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    tree = ET.parse(sitemap)
    ET.SubElement(ET.SubElement(tree.getroot(), f"{{{ns}}}url"), f"{{{ns}}}loc").text = BASE + ROUTE
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
