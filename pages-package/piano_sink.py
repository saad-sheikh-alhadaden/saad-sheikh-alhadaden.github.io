"""Install the Piano 2027 product and the kitchen-sinks collection."""
from html import escape
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from goccia_products import BASIN_PRICE_CSS, HEAD_ANCHOR, breadcrumb, get_panel, personalize_head, schema_tag
from home_showcase import asset
from meccanica_product import BASE, CATALOG, TEAM, dump, replace_once

COLLECTION = "kitchen-sinks"
COLLECTION_AR = "أحواض مجلى"
COLLECTION_EN = "Kitchen Sinks"
COLLECTION_URL = f"/{COLLECTION}/"
SLUG = "piano-sink-2027"
ROUTE = f"/{SLUG}/"
AR = "حوض مجلى بيانو إصدار 2027 مع قاعدة موبايل"
EN = "Piano Kitchen Sink with Phone Holder (2027 Edition)"
PRICE = 200
COLOR = "BLACK"
BADGE = "CHROME 304"
SIZE = "75x45 cm"
FEATURES = (
    "قاعدة موبايل مدمجة لمتابعة الوصفة أثناء التحضير.",
    "لوح تقطيع، وسلّة للفواكه، وسلّة للخضار.",
    "حامل للسكّينين.",
    "5 أوضاع لتدفّق الماء: وضعان من رأس الخلاط، أحدهما الرشّ، إضافةً إلى حنفية المجلى وشلّالين.",
    "مرشّ يدوي قابل للرفع من قاعدته لشطف حواف الحوض وزواياه.",
    "شاشة رقمية لدرجة حرارة الماء تعمل بتدفّقه من دون توصيل كهربائي.",
)
DESCRIPTION = " ".join(FEATURES)
INTRO = "تعرّف على حوض مجلى بيانو إصدار 2027، مع قاعدة موبايل وخيارات متعددة لتدفّق الماء."
PHOTO_LABELS = ("أثناء غسل الخضار", "تدفّق الشلّالين", "ملحقات التحضير", "شطف الخضار", "تفاصيل الشلّال")
CSS = BASIN_PRICE_CSS.replace("#basin-mixers",f"#{COLLECTION}") + """
#piano-sink-2027 .piano-size { margin: .85rem 0 1rem; }
#piano-sink-2027 .piano-size bdi {
  display: inline-flex; align-items: baseline; gap: .38em;
  padding: .38em .7em; color: #4a3418; background: #f7eedc;
  border: 1px solid #a68a56; border-radius: .38rem;
  font-size: 1rem; font-variant-numeric: tabular-nums;
}
#piano-sink-2027 .piano-size strong { font-weight: 750; }
#piano-sink-2027 .piano-finish { display: flex; align-items: center; gap: .55rem; margin-block: .9rem; }
#piano-sink-2027 .piano-finish i { background: #222; width: 1.15rem; height: 1.15rem; border-radius: 50%; border: 1px solid #6f5b44; }
#piano-sink-2027 .piano-features { border-block-start: 1px solid #b9a485; margin-block-start: 1.3rem; padding-block-start: 1rem; }
#piano-sink-2027 .piano-features h2 { font-size: 1.18rem; margin: 0 0 .55rem; }
#piano-sink-2027 .piano-features ul { padding-inline-start: 1.2rem; margin: .85rem 0 0; line-height: 1.75; }
#piano-sink-2027 .piano-material { display: inline-flex; gap: .35rem; align-items: center; padding: .2rem .55rem; border: 1px solid #8e785b; border-radius: .4rem; color: #5a452b; font-size: .79rem; font-weight: 750; }
"""


def install_piano_sink(out):
    start = out / "tall-goccia/index.html"
    catalog_path, = CATALOG.findall(start.read_text())
    source = (out / catalog_path.lstrip("/")).read_text()
    media = Path(__file__).with_name("piano-media")
    photos = [asset(out, f"{SLUG}-{i}.jpg", (media / f"{i}.jpg").read_bytes()) for i in range(1, 6)]
    cover = photos[0]
    sheet = asset(out, "piano-sink.css", CSS.encode())
    record = {"listOrder": 0.3, "listPath": ROUTE, "listLabel": f"{AR} · {EN}",
              "name": f"{AR} · {EN}", "search": f"{COLLECTION_AR} مجالي مطبخ {AR} {EN} أسود ستانلس black",
              "category": COLLECTION, "price": PRICE, "defaultColor": COLOR,
              "images": {COLOR: cover}, "favoriteKey": f"saad-{SLUG}-favorite"}
    source = replace_once(source, "const products = {", f'const products = {{\n  "{SLUG}": {dump(record)},')
    source = replace_once(source, 'const categoryScreens = new Set([', f'const categoryScreens = new Set(["{COLLECTION}", ')
    source = replace_once(source, '"jacuzzis-bathtubs", "basin-mixers"].includes(parent)',
                          f'"jacuzzis-bathtubs", "basin-mixers", "{COLLECTION}"].includes(parent)')
    new_catalog = asset(out, "storefront-catalog.js", source.encode())
    share = {key: {"path": route, "title": f"{label} | {TEAM}", "label": action}
             for key, route, label, action in (
                (COLLECTION, COLLECTION_URL, COLLECTION_AR, "مشاركة القسم"),
                (SLUG, ROUTE, AR, "مشاركة المنتج"))}
    share_entries = escape(dump(share)[1:-1], quote=True)
    for page in out.rglob("index.html"):
        document = page.read_text()
        if CATALOG.search(document) and catalog_path in document:
            page.write_text(document.replace(catalog_path, new_catalog)
                            .replace('data-share-pages="{', 'data-share-pages="{'+share_entries+',', 1))

    def head(doc, route, title, description, schemas, photo=None):
        doc = personalize_head(doc, route, f"{title} | {TEAM}", description, schemas, photo)
        if photo:
            doc = doc.replace('<meta property="og:image:type" content="image/webp">',
                              '<meta property="og:image:type" content="image/jpeg">', 1)
        return doc.replace(HEAD_ANCHOR, HEAD_ANCHOR+f'\n<link rel="stylesheet" href="{sheet}">', 1)

    template = (out / "basin-mixers/index.html").read_text()
    card = (f'<a class="hero mixer-product" href="{ROUTE}"><img width="790" height="988" src="{cover}" '
            f'alt="{AR} · أسود" decoding="async" loading="eager"><div class="mixer-product-copy"><strong>{AR}</strong>'
            f'<small><bdi lang="en" dir="ltr">{EN}</bdi></small>'
            f'<span class="basin-card-price" dir="ltr">${PRICE}</span></div></a>')
    category = (f'<section class="panel" id="{COLLECTION}"><header class="cabinet-heading">'
                f'<h1 data-screen-heading>{COLLECTION_AR}</h1><p lang="en" dir="ltr">{COLLECTION_EN}</p></header>'
                f'<div class="cabinet-gallery">{card}</div></section>')
    collection_schema = schema_tag({"@type": "CollectionPage", "url": BASE+COLLECTION_URL,
        "name": COLLECTION_AR, "alternateName": COLLECTION_EN, "description": INTRO,
        "mainEntity": {"@type": "ItemList", "numberOfItems": 1, "itemListElement":
                       [{"@type": "ListItem", "position": 1, "url": BASE+ROUTE}]}})
    (out / COLLECTION / "index.html").write_text(
        head(replace_once(template, get_panel(template,"basin-mixers"), category), COLLECTION_URL,
             COLLECTION_AR, INTRO, collection_schema+breadcrumb((COLLECTION_AR,COLLECTION_URL)),cover))

    template = start.read_text()
    orig = get_panel(template, "tall-goccia")
    panel = orig.replace('id="tall-goccia"', f'id="{SLUG}"').replace("خلاط مغسلة توب غوتشيا", AR)
    panel = panel.replace("Tall Mixer Goccia", EN).replace("$75", f"${PRICE}")
    panel = replace_once(panel, '<p class="price-tag">',
        f'<p class="piano-size"><bdi lang="en" dir="ltr">Size: <strong>{SIZE}</strong></bdi></p><p class="price-tag">')
    panel = re.sub(r'<img\b[^>]*fetchpriority="high">', f'<img width="790" height="988" src="{cover}" '
                   f'alt="{AR} · {PHOTO_LABELS[0]}" decoding="async" fetchpriority="high">', panel, count=1)
    thumbs = "".join(
        f'<button type="button" data-gallery-color="{COLOR}" data-gallery-src="{path}" data-width="790" data-height="988" '
        f'aria-label="{AR} · {label}" aria-pressed="{str(i==0).lower()}"><img width="790" height="988" '
        f'src="{path}" alt="" loading="lazy" decoding="async"></button>'
        for i,(path,label) in enumerate(zip(photos,PHOTO_LABELS)))
    panel = re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)', lambda m:m[1]+thumbs+m[2],panel,count=1,flags=re.S)
    panel = replace_once(panel, '<a href="/basin-mixers/">خلاطات مغسلة</a>', f'<a href="{COLLECTION_URL}">{COLLECTION_AR}</a>')
    finish = f'<p class="piano-finish"><span>اللون</span><i aria-hidden="true"></i><bdi lang="en" dir="ltr">{COLOR}</bdi></p>'
    panel,n = re.subn(r'<p class="goccia-finish-heading"[^>]*>.*?</p>\s*<div class="goccia-swatches"[^>]*>.*?</div>',
                     finish,panel,count=1,flags=re.S)
    if n != 1:
        raise ValueError("Missing color picker")
    items = "".join(f"<li>{escape(item)}</li>" for item in FEATURES)
    badge = (f'<span class="piano-material"><svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" '
             f'fill="none" stroke="currentColor"><path d="M8 1.5 14 4v4c0 3-3 5.2-6 6.5C5 13.2 2 11 2 8V4z"/></svg>'
             f'<bdi lang="en" dir="ltr">{BADGE}</bdi></span>')
    features = f'<div class="piano-features"><h2>المواصفات والملحقات</h2>{badge}<ul>{items}</ul></div>'
    panel,n = re.subn(r'<p class="product-description">.*?</p>', features,panel,count=1,flags=re.S)
    if n != 1:
        raise ValueError("Missing product description")
    product_schema = schema_tag({"@type":"Product","url":BASE+ROUTE,"name":AR,"alternateName":EN,
        "description":DESCRIPTION,"color":COLOR,"size":SIZE,"image":[BASE+path for path in photos],
        "additionalProperty":{"@type":"PropertyValue","name":"Material marking","value":BADGE},
        "offers":{"@type":"Offer","url":BASE+ROUTE,"price":PRICE,"priceCurrency":"USD"}})
    dest = out / SLUG
    dest.mkdir(exist_ok=True)
    (dest / "index.html").write_text(
        head(replace_once(template,orig,panel),ROUTE,AR,DESCRIPTION,
             product_schema+breadcrumb((COLLECTION_AR,COLLECTION_URL),(AR,ROUTE)),cover))

    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap = out / "sitemap.xml"
    tree = ET.parse(sitemap)
    ET.SubElement(ET.SubElement(tree.getroot(),f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+ROUTE
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
