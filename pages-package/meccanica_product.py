"""Publish the Meccanica product into the existing luxury mixer storefront."""
import html
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from home_showcase import asset

AR = "خلاط مغسلة توب ميكانيكا"
EN = "Tall Mixer Meccanica"
COLOR = "Black And Rose Gold"
PRICE = 175
TEAM = "شركة سعد شيخ الحدادين"
BASE = "https://saad1910.com"
ROUTE = "/meccanica/"
DESCRIPTION = f"{AR}، {EN} من ميلانو الإيطالية، بلون أسود وروز غولد."
PLAITING_CARD = re.compile(r'<a class="hero mixer-product" href="/plaiting/">.*?</a>', re.S)
CATALOG = re.compile(r'<script src="(/assets/storefront-catalog-[a-f0-9]+\.js)">')
SCHEMA = re.compile(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Meccanica template mismatch: {old[:90]}")
    return text.replace(old, new, 1)


def install_meccanica(out):
    photos = [asset(out, f"meccanica-{i}.webp",
                    (Path(__file__).with_name("meccanica") / f"{i}.webp").read_bytes())
              for i in range(1, 4)]
    p3 = photos[2]
    base_product = out / "plaiting/index.html"
    start = base_product.read_text()
    catalog_path, = CATALOG.findall(start)
    source = (out / catalog_path.lstrip("/")).read_text()
    card = (f'<a class="hero mixer-product" href="{ROUTE}">'
            f'<img width="790" height="988" src="{p3}" alt="{AR} بلون أسود وروز غولد" decoding="async" loading="lazy">'
            f'<div class="mixer-product-copy"><strong>{AR}</strong>'
            f'<small><bdi dir="ltr">{EN}</bdi></small> <span dir="ltr">${PRICE}</span></div></a>')

    match = re.search(r'^  "plaiting": .*?^  },\n', source, re.M | re.S)
    position = int(re.search(r'"listOrder": (\d+)', match[0])[1]) + 0.5
    info = {"listOrder": position, "listPath": ROUTE, "listLabel": f"{AR} · {EN}",
            "name": f"{EN} · {AR}", "search": f"{AR} {EN} Milano إيطالي أسود وروز غولد {COLOR} {PRICE}",
            "price": PRICE, "defaultColor": COLOR, "images": {COLOR: p3},
            "favoriteKey": "saad-meccanica-favorite"}
    source = source[:match.end()] + f'  "meccanica": {dump(info)},\n' + source[match.end():]
    new_catalog = asset(out, "storefront-catalog.js", source.encode())

    def listing_schema(m):
        node = json.loads(m[2])
        if node.get("@type") != "CollectionPage" or node.get("url") != BASE + "/mixers/":
            return m[0]
        listing = node["mainEntity"]
        entries = listing["itemListElement"]
        ix, = [i for i, item in enumerate(entries) if item["url"] == BASE + "/plaiting/"]
        entries.insert(ix + 1, {"@type": "ListItem", "url": BASE + ROUTE})
        for i, item in enumerate(entries, 1):
            item["position"] = i
        listing["numberOfItems"] = len(entries)
        return m[1] + dump(node) + m[3]

    def amend_listing(document):
        document = PLAITING_CARD.sub(lambda m: m[0] + "\n      " + card, document)
        return SCHEMA.sub(listing_schema, document) if BASE + "/mixers/" in document else document

    share_value = html.escape(dump({"meccanica": {"path": ROUTE, "title": f"{AR} | {TEAM}",
                                                "label": "مشاركة المنتج"}})[1:-1], quote=True)
    def add_share(document):
        prefix = 'data-share-pages="{'
        return document.replace(prefix, prefix + share_value + ',', 1)

    for page in out.rglob("index.html"):
        content = page.read_text()
        revised = amend_listing(add_share(content.replace(catalog_path, new_catalog))) if catalog_path in content else content
        if revised != content:
            page.write_text(revised)

    head, separator, body = start.partition('<div class="app">')
    head = head.replace('data-screen="plaiting"', 'data-screen="meccanica"')
    head = re.sub(r'<title>.*?</title>', f'<title>{AR} | {TEAM}</title>', head, count=1)
    head = head.replace(BASE + "/plaiting/", BASE + ROUTE).replace("/assets/plaiting-cover.webp", p3)
    head = re.sub(r'(<meta (?:name|property)="(?:og:description|description)" content=")[^"]*', lambda m: m[1]+DESCRIPTION, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1]+f"{AR} | {TEAM}", head)
    head = head.replace("Tall Mixer PLAITING | خلاط مغسلة توب بليتينغ", f"{EN} | {AR}")
    def product_schema(m):
        node = json.loads(m[2])
        if node.get("@type") == "Product":
            node = {"@context": "https://schema.org", "@type": "Product", "name": AR,
                    "alternateName": EN, "description": DESCRIPTION, "url": BASE+ROUTE,
                    "brand": {"@type": "Brand", "name": "Milano"}, "color": COLOR,
                    "image": [BASE + path for path in (photos[2], photos[0], photos[1])],
                    "offers": {"@type": "Offer", "url": BASE+ROUTE, "price": PRICE,
                               "priceCurrency": "USD"}}
            return m[1] + dump(node) + m[3]
        if node.get("@type") == "BreadcrumbList":
            node["itemListElement"][-1].update(name=AR, item=BASE+ROUTE)
            return m[1] + dump(node) + m[3]
        return m[0]
    head = SCHEMA.sub(product_schema, head)
    panel = re.search(r'    <section id="plaiting">.*?</section>', body, re.S)[0]
    gallery_labels = [f"{AR} أثناء الاستخدام", f"{AR} · تفاصيل النقش", f"{AR} · لقطة علوية"]
    thumbnails = ''.join(
        f'<button type="button" data-gallery-src="{path}" data-width="790" data-height="988" '
        f'aria-label="{label}" aria-pressed="{str(i == 2).lower()}"><img width="790" height="988" '
        f'src="{path}" alt="" loading="lazy" decoding="async"></button>'
        for i, (path, label) in enumerate(zip(photos, gallery_labels))
    )
    panel_new = (panel.replace('id="plaiting"', 'id="meccanica"')
                 .replace('width="570" height="715"', 'width="790" height="988"')
                 .replace('/assets/plaiting-cover.webp', p3)
                 .replace('غلاف خلاط مغسلة توب بليتينغ بلون روز غولد', gallery_labels[2])
                 .replace('خلاط مغسلة توب بليتينغ', AR).replace("Tall Mixer PLAITING", EN)
                 .replace("$200", f"${PRICE}"))
    panel_new = re.sub(r'(<div class="options" aria-label="الألوان">).*?</div>',
        lambda m: m[1] + f'<button type="button" class="option" data-color="{COLOR}" style="--store-finish:linear-gradient(135deg,#242121 0 49%,#b77a71 51% 100%)" data-photo-label="{gallery_labels[2]}" aria-pressed="true">{COLOR}</button></div>',
        panel_new, count=1, flags=re.S)
    panel_new = replace_once(panel_new, '<div class="product-info">', '<div class="product-info">'
        f'<div class="product-gallery" role="group" aria-label="صور المنتج">{thumbnails}</div>')
    body = amend_listing(add_share(replace_once(body, panel, panel_new))).replace(catalog_path, new_catalog)
    target = out / "meccanica/index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(head + separator + body)

    sitemap = out / "sitemap.xml"
    namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", namespace)
    tree = ET.parse(sitemap)
    ET.SubElement(ET.SubElement(tree.getroot(), f"{{{namespace}}}url"), f"{{{namespace}}}loc").text = BASE + ROUTE
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
