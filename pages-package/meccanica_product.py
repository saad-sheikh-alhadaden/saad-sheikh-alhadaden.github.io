"""Publish additions to the luxury mixer storefront using its existing Milano product layout."""
import html
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from home_showcase import asset

TEAM = "شركة سعد شيخ الحدادين"
BASE = "https://saad1910.com"
CATALOG = re.compile(r'<script src="(/assets/storefront-catalog-[a-f0-9]+\.js)">')
SCHEMA = re.compile(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Luxury mixer template mismatch: {old[:90]}")
    return text.replace(old, new, 1)


def install_meccanica(out):
    ar = "خلاط مغسلة توب ميكانيكا"
    install_mixer(
        out, slug="meccanica", after="plaiting", ar=ar, en="Tall Mixer Meccanica",
        color="Black And Rose Gold", color_ar="أسود وروز غولد", price=175, cover=2,
        finish="linear-gradient(135deg,#242121 0 49%,#b77a71 51% 100%)",
        description=f"{ar}، Tall Mixer Meccanica من ميلانو الإيطالية، بلون أسود وروز غولد.",
        labels=("أثناء الاستخدام", "· تفاصيل النقش", "· لقطة علوية"),
    )


def install_solaris(out):
    install_mixer(
        out, slug="solaris", after="meccanica", ar="خلاط مغسلة سيلاريس", en="Solaris Basin Mixer",
        color="CHROME", color_ar="كروم", price=200, cover=0,
        finish="linear-gradient(135deg,#737983 0%,#ecedf0 46%,#a7aab0 100%)",
        description="خلاط مغسلة إيطالي بتشطيب كروم لامع. قوسه العالي بيعطي مساحة مريحة للاستخدام اليومي، ومقبضه الدائري المنقوش منفصل عن جسم الخلاط، وبتلفّه لتضبط حرارة المي.",
        labels=("أثناء الاستخدام", "· لقطة بالخلفية الخمرية", "· لقطة أمامية"),
        show_description=True,
    )


def install_mixer(out, *, slug, after, ar, en, color, color_ar, price, cover,
                  finish, description, labels, show_description=False):
    route = f"/{slug}/"
    anchor = f"/{after}/"
    anchor_card = re.compile(r'<a class="hero mixer-product" href="' + re.escape(anchor) + r'">.*?</a>', re.S)
    photos = [asset(out, f"{slug}-{i}.webp",
                    (Path(__file__).with_name(slug) / f"{i}.webp").read_bytes())
              for i in range(1, 4)]
    cover_path = photos[cover]
    base_product = out / "plaiting/index.html"
    start = base_product.read_text()
    catalog_path, = CATALOG.findall(start)
    source = (out / catalog_path.lstrip("/")).read_text()
    card = (f'<a class="hero mixer-product" href="{route}">'
            f'<img width="790" height="988" src="{cover_path}" alt="{ar} بلون {color_ar}" decoding="async" loading="lazy">'
            f'<div class="mixer-product-copy"><strong>{ar}</strong>'
            f'<small><bdi dir="ltr">{en}</bdi></small> <span dir="ltr">${price}</span></div></a>')

    entry = r'^  "' + re.escape(after) + r'": '
    match = (re.search(entry + r'[^\n]*},\n', source, re.M)
             or re.search(entry + r'.*?^  },\n', source, re.M | re.S))
    position = float(re.search(r'"listOrder":\s*(\d+(?:\.\d+)?)', match[0])[1]) + (0.5 if after == "plaiting" else 0.25)
    info = {"listOrder": position, "listPath": route, "listLabel": f"{ar} · {en}",
            "name": f"{en} · {ar}", "search": f"{ar} {en} Milano إيطالي {color_ar} {color} {price}",
            "price": price, "defaultColor": color, "images": {color: cover_path},
            "favoriteKey": f"saad-{slug}-favorite"}
    source = source[:match.end()] + f'  "{slug}": {dump(info)},\n' + source[match.end():]
    new_catalog = asset(out, "storefront-catalog.js", source.encode())

    def listing_schema(m):
        node = json.loads(m[2])
        if node.get("@type") != "CollectionPage" or node.get("url") != BASE + "/mixers/":
            return m[0]
        listing = node["mainEntity"]
        entries = listing["itemListElement"]
        ix, = [i for i, item in enumerate(entries) if item["url"] == BASE + anchor]
        entries.insert(ix + 1, {"@type": "ListItem", "url": BASE + route})
        for i, item in enumerate(entries, 1):
            item["position"] = i
        listing["numberOfItems"] = len(entries)
        return m[1] + dump(node) + m[3]

    def amend_listing(document):
        document = anchor_card.sub(lambda m: m[0] + "\n      " + card, document)
        return SCHEMA.sub(listing_schema, document) if BASE + "/mixers/" in document else document

    share_value = html.escape(dump({slug: {"path": route, "title": f"{ar} | {TEAM}",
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
    head = head.replace('data-screen="plaiting"', f'data-screen="{slug}"')
    head = re.sub(r'<title>.*?</title>', f'<title>{ar} | {TEAM}</title>', head, count=1)
    head = head.replace(BASE + "/plaiting/", BASE + route).replace("/assets/plaiting-cover.webp", cover_path)
    head = re.sub(r'(<meta (?:name|property)="(?:og:description|description)" content=")[^"]*', lambda m: m[1]+description, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1]+f"{ar} | {TEAM}", head)
    head = head.replace("Tall Mixer PLAITING | خلاط مغسلة توب بليتينغ", f"{en} | {ar}")
    def product_schema(m):
        node = json.loads(m[2])
        if node.get("@type") == "Product":
            node = {"@context": "https://schema.org", "@type": "Product", "name": ar,
                    "alternateName": en, "description": description, "url": BASE+route,
                    "brand": {"@type": "Brand", "name": "Milano"}, "color": color,
                    "image": [BASE + path for path in [cover_path, *(path for path in photos if path != cover_path)]],
                    "offers": {"@type": "Offer", "url": BASE+route, "price": price,
                               "priceCurrency": "USD"}}
            return m[1] + dump(node) + m[3]
        if node.get("@type") == "BreadcrumbList":
            node["itemListElement"][-1].update(name=ar, item=BASE+route)
            return m[1] + dump(node) + m[3]
        return m[0]
    head = SCHEMA.sub(product_schema, head)
    panel = re.search(r'    <section id="plaiting">.*?</section>', body, re.S)[0]
    gallery_labels = [f"{ar} {label}" for label in labels]
    thumbnails = ''.join(
        f'<button type="button" data-gallery-src="{path}" data-width="790" data-height="988" '
        f'aria-label="{label}" aria-pressed="{str(i == cover).lower()}"><img width="790" height="988" '
        f'src="{path}" alt="" loading="lazy" decoding="async"></button>'
        for i, (path, label) in enumerate(zip(photos, gallery_labels))
    )
    panel_new = (panel.replace('id="plaiting"', f'id="{slug}"')
                 .replace('width="570" height="715"', 'width="790" height="988"')
                 .replace('/assets/plaiting-cover.webp', cover_path)
                 .replace('غلاف خلاط مغسلة توب بليتينغ بلون روز غولد', gallery_labels[cover])
                 .replace('خلاط مغسلة توب بليتينغ', ar).replace("Tall Mixer PLAITING", en)
                 .replace("$200", f"${price}"))
    panel_new = re.sub(r'(<div class="options" aria-label="الألوان">).*?</div>',
        lambda m: m[1] + f'<button type="button" class="option" data-color="{color}" style="--store-finish:{finish}" data-photo-label="{gallery_labels[cover]}" aria-pressed="true">{color}</button></div>',
        panel_new, count=1, flags=re.S)
    panel_new = replace_once(panel_new, '<div class="product-info">', '<div class="product-info">'
        f'<div class="product-gallery" role="group" aria-label="صور المنتج">{thumbnails}</div>')
    if show_description:
        panel_new = replace_once(panel_new, '<div class="warranty">',
            f'<p class="product-description">{html.escape(description)}</p><div class="warranty">')
    body = amend_listing(add_share(replace_once(body, panel, panel_new))).replace(catalog_path, new_catalog)
    target = out / slug / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(head + separator + body)

    sitemap = out / "sitemap.xml"
    namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", namespace)
    tree = ET.parse(sitemap)
    ET.SubElement(ET.SubElement(tree.getroot(), f"{{{namespace}}}url"), f"{{{namespace}}}loc").text = BASE + route
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
