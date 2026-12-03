"""Publish the separate tall and short Goccia basin mixers."""
from html import escape
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from home_showcase import asset
from meccanica_product import BASE, CATALOG, SCHEMA, TEAM, dump, replace_once

COLLECTION = "basin-mixers"
AR = "خلاطات مغسلة"
EN = "Basin Mixers"
COLLECTION_URL = f"/{COLLECTION}/"
INTRO = "تعرّف على غوتشيا الطويل والقصير، بأربعة تشطيبات تناسب تنسيقات مختلفة للمغسلة."
COLORS = (
    ("chrome", "CHROME", "كروم", "linear-gradient(135deg,#737983,#ecedf0,#a7aab0)"),
    ("black", "MATT BLACK", "أسود مطفي", "#222222"),
    ("gold", "GOLD", "ذهبي لامع", "linear-gradient(135deg,#8b5810,#ffd277,#ad6c14)"),
    ("rose-gold", "ROSE GOLD", "روز غولد لامع", "linear-gradient(135deg,#9c5847,#ffc4a5,#a76350)"),
)
DEFAULT = COLORS[0][1]
MODELS = (
    ("tall-goccia", "خلاط مغسلة توب غوتشيا", "Tall Mixer Goccia", 75, (2, 3, 4),
     "قوسٌ عالٍ ينتهي بقطرة، ومقبضٌ رفيع يحافظ على خفّة التصميم. صُمّم بارتفاع يناسب المغاسل التي تُركّب فوق السطح، ويمنح مساحة أوسع بين مخرج الماء وحافة الحوض."),
    ("goccia", "خلاط مغسلة غوتشيا", "Goccia Basin Mixer", 60, (1, 5, 6),
     "توقيع غوتشيا نفسه بارتفاع أقل: قوسٌ انسيابي، نهاية بشكل قطرة، ومقبضٌ رفيع. خيار متناسق مع المغاسل المدمجة، خصوصاً عندما يكون المطلوب حضوراً أخفّ على سطح المغسلة."),
)
MEDIA = Path(__file__).with_name("goccia-media")


def schema_tag(node):
    return '<script type="application/ld+json">' + dump({"@context": "https://schema.org", **node}) + "</script>"


def breadcrumb(*tail):
    return schema_tag({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": BASE + route}
        for i, (label, route) in enumerate((("الرئيسية", "/"), ("المجموعات", "/collections/"), *tail), 1)
    ]})


def get_panel(document, slug):
    return re.search(r'<section\b[^>]*\bid="' + slug + r'"[^>]*>.*?</section>', document, re.S)[0]


def personalize_head(document, route, title, description, schemas, photo=None):
    head, sep, body = document.partition('<div class="app">')
    if not sep:
        raise ValueError("Missing Goccia storefront shell")
    head = re.sub(r'data-screen="[^"]+"', f'data-screen="{route.strip("/")}"', head, count=1)
    head = re.sub(r'<title>.*?</title>', f'<title>{escape(title)}</title>', head, count=1, flags=re.S)
    values = {"description": description, "og:description": description, "og:title": title, "og:url": BASE + route}
    if photo:
        values.update({"og:image": BASE + photo,"og:image:alt":title.split(" | ",1)[0],"og:image:width":"790",
                       "og:image:height":"988","og:image:type":"image/webp","twitter:image":BASE+photo,
                       "twitter:image:alt":title.split(" | ",1)[0]})
    for key, value in values.items():
        pattern = r'(<meta (?:name|property)="' + re.escape(key) + r'" content=")[^"]*"'
        head, n = re.subn(pattern, lambda m: m[1]+escape(value, quote=True)+'"', head)
        if not n:
            attr = "property" if key.startswith("og:") else "name"
            head = head.replace("</head>", f'<meta {attr}="{key}" content="{escape(value, quote=True)}">\n</head>', 1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]+"', lambda m:m[1]+BASE+route+'"', head, count=1)
    if photo:
        head = re.sub(r'(<link rel="preload" as="image" href=")[^"]+"', lambda m:m[1]+photo+'"',head,count=1)
    head = SCHEMA.sub("", head)
    return head.replace("</head>", schemas+"\n</head>", 1)+sep+body


def install_goccia(out):
    collection_source = out / "mixers/index.html"
    product_source = out / "solaris/index.html"
    starter = product_source.read_text()
    catalog_path, = CATALOG.findall(starter)
    source = (out / catalog_path.lstrip("/")).read_text()
    media = {}
    share = {COLLECTION: {"path": COLLECTION_URL, "title": f"{AR} | {TEAM}", "label": "مشاركة القسم"}}
    records = {}
    for position, (slug, ar, en, price, angles, description) in enumerate(MODELS):
        route = f"/{slug}/"
        media[slug] = {label: [asset(out, f"{slug}-{k}-{pos+1}.webp",
                                    (MEDIA / f"{k}-{angle:02}.webp").read_bytes())
                               for pos, angle in enumerate(angles)]
                       for k, label, _, _ in COLORS}
        images = {label: paths[0] for label, paths in media[slug].items()}
        records[slug] = {"listOrder": 0.1+position/10, "listPath": route, "listLabel": f"{ar} · {en}",
                         "name": f"{ar} · {en}", "search": f"{AR} {ar} {en.lower()} كروم أسود ذهبي روز غولد chrome matt black gold rose gold",
                         "category": COLLECTION, "price": price, "defaultColor": DEFAULT, "images": images,
                         "favoriteKey": f"saad-{slug}-favorite"}
        share[slug] = {"path": route, "title": f"{ar} | {TEAM}", "label": "مشاركة المنتج"}
    record_lines = "".join(f'\n  "{slug}": {dump(record)},' for slug, record in records.items())
    source = replace_once(source, "const products = {", "const products = {"+record_lines)
    source = replace_once(source, 'const categoryScreens = new Set([', 'const categoryScreens = new Set(["basin-mixers", ')
    source = replace_once(source, '(["java-mix", "accessories", "toilets", "jacuzzis-bathtubs"].includes(parent)',
                          '(["java-mix", "accessories", "toilets", "jacuzzis-bathtubs", "basin-mixers"].includes(parent)')
    new_catalog = asset(out, "storefront-catalog.js", source.encode())
    share_entries = escape(dump(share)[1:-1], quote=True)
    for page in out.rglob("index.html"):
        document = page.read_text()
        if CATALOG.search(document) and catalog_path in document:
            revised = document.replace(catalog_path, new_catalog).replace('data-share-pages="{', 'data-share-pages="{'+share_entries+',', 1)
            page.write_text(revised)

    cards = []
    for slug, ar, en, price, *_ in MODELS:
        cover = media[slug][DEFAULT][0]
        cards.append(f'<a class="hero mixer-product" href="/{slug}/"><img width="790" height="988" '
                     f'src="{cover}" alt="{ar} بالكروم" decoding="async" loading="lazy">'
                     f'<div class="mixer-product-copy"><strong>{ar}</strong>'
                     f'<small><bdi lang="en" dir="ltr">{en}</bdi></small> <span dir="ltr">${price}</span></div></a>')
    category = (f'<section class="panel" id="{COLLECTION}"><header class="cabinet-heading">'
                f'<h1 data-screen-heading>{AR}</h1><p lang="en" dir="ltr">{EN}</p></header>'
                f'<div class="cabinet-gallery">{"".join(cards)}</div></section>')
    collection_schema = schema_tag({"@type":"CollectionPage","url":BASE+COLLECTION_URL,
        "name":AR,"alternateName":EN,"description":INTRO,
        "mainEntity":{"@type":"ItemList","numberOfItems":len(cards),"itemListElement":[
            {"@type":"ListItem","position":i,"url":BASE+f"/{m[0]}/"} for i,m in enumerate(MODELS,1)]}})
    document = collection_source.read_text()
    document = replace_once(document, get_panel(document, "mixers"), category)
    document = personalize_head(document, COLLECTION_URL, f"{AR} | {TEAM}", INTRO,
                                collection_schema+breadcrumb((AR,COLLECTION_URL)))
    (out / COLLECTION).mkdir(exist_ok=True)
    (out / COLLECTION / "index.html").write_text(document)

    template = product_source.read_text()
    orig = get_panel(template, "solaris")
    for slug, ar, en, price, _, description in MODELS:
        route = f"/{slug}/"
        photo = media[slug][DEFAULT][0]
        cover_label = f"{ar} · كروم · 1"
        panel = orig.replace('id="solaris"', f'id="{slug}"').replace("خلاط مغسلة سيلاريس", ar)
        panel = panel.replace("Solaris Basin Mixer", en).replace("$200", f"${price}")
        panel = re.sub(r'<img\b[^>]*fetchpriority="high">', f'<img width="790" height="988" src="{photo}" '
                       f'alt="{cover_label}" decoding="async" fetchpriority="high">', panel, count=1)
        panel = re.sub(r'<span class="velato-origin"[^>]*>.*?</span>|<div class="milano-price-row">.*?</div>', "", panel, flags=re.S)
        thumbs = "".join(
            f'<button type="button" data-gallery-color="{label}" data-gallery-src="{path}" data-width="790" data-height="988" '
            f'aria-label="{ar} · {name} · {i+1}" aria-pressed="{str(label==DEFAULT and i==0).lower()}"'
            f'{" hidden" if label!=DEFAULT else ""}><img width="790" height="988" src="{path}" alt="" loading="lazy" decoding="async"></button>'
            for _,label,name,_ in COLORS for i,path in enumerate(media[slug][label]))
        panel = re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)',lambda m:m[1]+thumbs+m[2],panel,count=1,flags=re.S)
        panel = re.sub(r'<nav class="catalog-trail"[^>]*>.*?</nav>',"",panel,count=1,flags=re.S)
        panel = replace_once(panel, '<p class="category">خلاطات المغاسل</p>', f'<p class="category"><a href="{COLLECTION_URL}">{AR}</a></p>')
        panel = re.sub(r'<p class="product-description">.*?</p>', "", panel,count=1,flags=re.S)
        panel = replace_once(panel, f'<p class="price-tag">${price}</p>', f'<p class="price-tag">${price}</p>'
                             f'<p class="product-description">{escape(description)}</p>')
        swatches = "".join(
            f'<button type="button" class="option" data-color="{label}" style="--store-finish:{finish}" '
            f'aria-pressed="{str(label==DEFAULT).lower()}"><bdi lang="en" dir="ltr">{label}</bdi></button>'
            for _,label,_,finish in COLORS)
        panel = re.sub(r'(<div class="options"[^>]*>).*?</div>',lambda m:m[1]+swatches+'</div>',panel,count=1,flags=re.S)
        product = {"@type":"Product","url":BASE+route,"name":ar,"alternateName":en,"description":description,
                   "color":list(media[slug]),"image":[BASE+path for p in media[slug].values() for path in p],
                   "offers":{"@type":"Offer","url":BASE+route,"price":price,"priceCurrency":"USD"}}
        document = personalize_head(replace_once(template,orig,panel),route,f"{ar} | {TEAM}",description,
                           schema_tag(product)+breadcrumb((AR,COLLECTION_URL),(ar,route)),photo)
        (out / slug).mkdir(exist_ok=True)
        (out / slug / "index.html").write_text(document)

    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = out / "sitemap.xml"
    tree = ET.parse(sitemap)
    for route in [COLLECTION_URL, *(f"/{m[0]}/" for m in MODELS)]:
        ET.SubElement(ET.SubElement(tree.getroot(), f"{{{ns}}}url"), f"{{{ns}}}loc").text=BASE+route
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
