"""Install the kitchen-sinks collection and its product pages."""
from dataclasses import dataclass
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
COLOR = "BLACK"
BADGE = "CHROME 304"
SIZE = "75x45 cm"
INTRO = "تعرّف على حوضَي سمارت وبيانو إصدار 2027، مع قاعدة موبايل مدمجة وخيارات متعددة لتدفّق الماء."


@dataclass(frozen=True)
class Sink:
    slug: str
    ar: str
    en: str
    price: int
    directory: str
    features: tuple[str, ...]
    labels: tuple[str, ...]
    dimensions: tuple[tuple[int, int], ...]

    @property
    def route(self):
        return f"/{self.slug}/"


SINKS = (
    Sink(
        "smart-sink-2027",
        "حوض مجلى سمارت إصدار 2027 مع مجفف يدين ومع قاعدة موبايل",
        "Smart Kitchen Sink with Hand Dryer and Phone Holder (2027 Edition)",
        300,
        "smart-sink-media",
        (
            "مجفف يدين مدمج بشاشة تعرض مدة التجفيف ودرجة الحرارة.",
            "قاعدة موبايل مدمجة لمتابعة الوصفة أثناء التحضير.",
            "لوح تقطيع، وسلّة للفواكه، وسلّة للخضار.",
            "شلّالان لتدفّق الماء، وقاعدة مدمجة لشطف الكاسات.",
            "خلاط مجلى برأس قابل للسحب لسهولة شطف الصحون وزوايا الحوض.",
            "شاشة رقمية لدرجة حرارة الماء تعمل بتدفّقه من دون توصيل كهربائي.",
        ),
        ("الحوض مع ملحقات التحضير", "خلاط المجلى برأسه القابل للسحب",
         "تفاصيل الشاشة", "الحنفية الإضافية", "موزّع الصابون"),
        ((1122, 1402),) * 4 + ((1121, 1403),),
    ),
    Sink(
        "piano-sink-2027",
        "حوض مجلى بيانو إصدار 2027 مع قاعدة موبايل",
        "Piano Kitchen Sink with Phone Holder (2027 Edition)",
        200,
        "piano-media",
        (
            "قاعدة موبايل مدمجة لمتابعة الوصفة أثناء التحضير.",
            "لوح تقطيع، وسلّة للفواكه، وسلّة للخضار.",
            "حامل للسكّينين.",
            "5 أوضاع لتدفّق الماء: وضعان من رأس الخلاط، أحدهما الرشّ، إضافةً إلى حنفية المجلى وشلّالين.",
            "مرشّ يدوي قابل للرفع من قاعدته لشطف حواف الحوض وزواياه.",
            "شاشة رقمية لدرجة حرارة الماء تعمل بتدفّقه من دون توصيل كهربائي.",
        ),
        ("أثناء غسل الخضار", "تدفّق الشلّالين", "ملحقات التحضير", "شطف الخضار", "تفاصيل الشلّال"),
        ((790, 988),) * 5,
    ),
)

CSS = BASIN_PRICE_CSS.replace("#basin-mixers",f"#{COLLECTION}") + """
:is(#piano-sink-2027, #smart-sink-2027) .piano-size { margin: .85rem 0 1rem; }
:is(#piano-sink-2027, #smart-sink-2027) .piano-size bdi {
  display: inline-flex; align-items: baseline; gap: .38em;
  padding: .38em .7em; color: #4a3418; background: #f7eedc;
  border: 1px solid #a68a56; border-radius: .38rem;
  font-size: 1rem; font-variant-numeric: tabular-nums;
}
:is(#piano-sink-2027, #smart-sink-2027) .piano-size strong { font-weight: 750; }
:is(#piano-sink-2027, #smart-sink-2027) .piano-finish { display: flex; align-items: center; gap: .55rem; margin-block: .9rem; }
:is(#piano-sink-2027, #smart-sink-2027) .piano-finish i { background: #222; width: 1.15rem; height: 1.15rem; border-radius: 50%; border: 1px solid #6f5b44; }
:is(#piano-sink-2027, #smart-sink-2027) .piano-features { border-block-start: 1px solid #b9a485; margin-block-start: 1.3rem; padding-block-start: 1rem; }
:is(#piano-sink-2027, #smart-sink-2027) .piano-features h2 { font-size: 1.18rem; margin: 0 0 .55rem; }
:is(#piano-sink-2027, #smart-sink-2027) .piano-features ul { padding-inline-start: 1.2rem; margin: .85rem 0 0; line-height: 1.75; }
:is(#piano-sink-2027, #smart-sink-2027) .piano-material { display: inline-flex; gap: .35rem; align-items: center; padding: .2rem .55rem; border: 1px solid #8e785b; border-radius: .4rem; color: #5a452b; font-size: .79rem; font-weight: 750; }
"""


SMART_PRICE_CSS = """
#smart-sink-2027 .product-purchase-price .holiday-price-pair {
  align-items: center;
  gap: .3rem .55rem;
}
#smart-sink-2027 .product-purchase-price .holiday-price-pair > strong {
  padding: .14em .28em;
  border: 1px solid #afcab8;
  border-radius: .28em;
  background: #e3efe6;
  color: #174b35;
  font-size: clamp(1.7rem, 7.4vw, 2.2rem);
  font-weight: 850;
  line-height: 1.05;
  white-space: nowrap;
}
#smart-sink-2027 .product-purchase-price .holiday-price-pair > del {
  color: #555955;
  font-size: clamp(.9rem, 4vw, 1.13rem);
  font-weight: 600;
  opacity: 1;
  text-decoration-color: #666b66;
  text-decoration-thickness: 1px;
  white-space: nowrap;
}
#smart-sink-2027 .product-purchase-price .holiday-product-note { color: #315a46; }
#smart-sink-2027 .product-purchase-card:has(.holiday-price-pair) .product-purchase-button > bdi {
  color: #d7eddd;
}
"""


def install_kitchen_sinks(out):
    start = out / "tall-goccia/index.html"
    catalog_path, = CATALOG.findall(start.read_text())
    source = (out / catalog_path.lstrip("/")).read_text()
    media = {
        m.slug: [asset(out, f"{m.slug}-{i}.jpg",
                       (Path(__file__).with_name(m.directory) / f"{i}.jpg").read_bytes())
                 for i in range(1, len(m.labels) + 1)]
        for m in SINKS
    }
    sheet = asset(out, "kitchen-sinks.css", CSS.encode())
    records = {}
    share = {COLLECTION: {"path": COLLECTION_URL, "title": f"{COLLECTION_AR} | {TEAM}",
                          "label": "مشاركة القسم"}}
    for i, m in enumerate(SINKS):
        records[m.slug] = {
            "listOrder": (2+i)/10, "listPath": m.route, "listLabel": f"{m.ar} · {m.en}",
            "name": f"{m.ar} · {m.en}", "search": f"{COLLECTION_AR} مجالي مطبخ {m.ar} {m.en} أسود ستانلس black",
            "category": COLLECTION, "price": m.price, "defaultColor": COLOR,
            "images": {COLOR: media[m.slug][0]}, "favoriteKey": f"saad-{m.slug}-favorite",
        }
        share[m.slug] = {"path": m.route, "title": f"{m.ar} | {TEAM}", "label": "مشاركة المنتج"}
    record_lines = "".join(f'\n  "{slug}": {dump(record)},' for slug, record in records.items())
    source = replace_once(source, "const products = {", "const products = {" + record_lines)
    source = replace_once(source, 'const categoryScreens = new Set([', f'const categoryScreens = new Set(["{COLLECTION}", ')
    source = replace_once(source, '"jacuzzis-bathtubs", "basin-mixers"].includes(parent)',
                          f'"jacuzzis-bathtubs", "basin-mixers", "{COLLECTION}"].includes(parent)')
    new_catalog = asset(out, "storefront-catalog.js", source.encode())
    share_entries = escape(dump(share)[1:-1], quote=True)
    for page in out.rglob("index.html"):
        document = page.read_text()
        if CATALOG.search(document) and catalog_path in document:
            page.write_text(document.replace(catalog_path, new_catalog)
                            .replace('data-share-pages="{', 'data-share-pages="{'+share_entries+',', 1))

    def head(doc, route, title, description, schemas, photo, dimensions):
        doc = personalize_head(doc, route, f"{title} | {TEAM}", description, schemas, photo)
        w, h = dimensions
        doc = doc.replace('<meta property="og:image:type" content="image/webp">',
                          '<meta property="og:image:type" content="image/jpeg">', 1)
        doc = re.sub(r'(<meta property="og:image:width" content=")[^"]+', lambda match: match[1]+str(w), doc, count=1)
        doc = re.sub(r'(<meta property="og:image:height" content=")[^"]+', lambda match: match[1]+str(h), doc, count=1)
        return doc.replace(HEAD_ANCHOR, HEAD_ANCHOR+f'\n<link rel="stylesheet" href="{sheet}">', 1)

    template = (out / "basin-mixers/index.html").read_text()
    cards = []
    for m in SINKS:
        w, h = m.dimensions[0]
        cards.append(f'<a class="hero mixer-product" href="{m.route}"><img width="{w}" height="{h}" '
                     f'src="{media[m.slug][0]}" alt="{m.ar} · أسود" decoding="async" loading="eager">'
                     f'<div class="mixer-product-copy"><strong>{m.ar}</strong>'
                     f'<small><bdi lang="en" dir="ltr">{m.en}</bdi></small>'
                     f'<span class="basin-card-price" dir="ltr">${m.price}</span></div></a>')
    category = (f'<section class="panel" id="{COLLECTION}"><header class="cabinet-heading">'
                f'<h1 data-screen-heading>{COLLECTION_AR}</h1><p lang="en" dir="ltr">{COLLECTION_EN}</p></header>'
                f'<div class="cabinet-gallery">{"".join(cards)}</div></section>')
    collection_schema = schema_tag({"@type": "CollectionPage", "url": BASE+COLLECTION_URL,
        "name": COLLECTION_AR, "alternateName": COLLECTION_EN, "description": INTRO,
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(SINKS), "itemListElement":
                       [{"@type": "ListItem", "position": i, "url": BASE+m.route}
                        for i, m in enumerate(SINKS, 1)]}})
    (out / COLLECTION / "index.html").write_text(
        head(replace_once(template, get_panel(template,"basin-mixers"), category), COLLECTION_URL,
             COLLECTION_AR, INTRO, collection_schema+breadcrumb((COLLECTION_AR,COLLECTION_URL)),
             media[SINKS[0].slug][0], SINKS[0].dimensions[0]))

    template = start.read_text()
    orig = get_panel(template, "tall-goccia")
    for m in SINKS:
        photos = media[m.slug]
        cover = photos[0]
        w, h = m.dimensions[0]
        description = " ".join(m.features)
        panel = orig.replace('id="tall-goccia"', f'id="{m.slug}"').replace("خلاط مغسلة توب غوتشيا", m.ar)
        panel = panel.replace("Tall Mixer Goccia", m.en).replace("$75", f"${m.price}")
        panel = replace_once(panel, '<p class="price-tag">',
            f'<p class="piano-size"><bdi lang="en" dir="ltr">Size: <strong>{SIZE}</strong></bdi></p><p class="price-tag">')
        panel = re.sub(r'<img\b[^>]*fetchpriority="high">', f'<img width="{w}" height="{h}" src="{cover}" '
                       f'alt="{m.ar} · {m.labels[0]}" decoding="async" fetchpriority="high">', panel, count=1)
        thumbs = "".join(
            f'<button type="button" data-gallery-color="{COLOR}" data-gallery-src="{path}" data-width="{w}" data-height="{h}" '
            f'aria-label="{m.ar} · {label}" aria-pressed="{str(i==0).lower()}"><img width="{w}" height="{h}" '
            f'src="{path}" alt="" loading="lazy" decoding="async"></button>'
            for i,(path,label,(w,h)) in enumerate(zip(photos,m.labels,m.dimensions,strict=True)))
        panel = re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)', lambda m:m[1]+thumbs+m[2],panel,count=1,flags=re.S)
        panel = replace_once(panel, '<a href="/basin-mixers/">خلاطات مغسلة</a>', f'<a href="{COLLECTION_URL}">{COLLECTION_AR}</a>')
        finish = f'<p class="piano-finish"><span>اللون</span><i aria-hidden="true"></i><bdi lang="en" dir="ltr">{COLOR}</bdi></p>'
        panel,n = re.subn(r'<p class="goccia-finish-heading"[^>]*>.*?</p>\s*<div class="goccia-swatches"[^>]*>.*?</div>',
                         finish,panel,count=1,flags=re.S)
        if n != 1:
            raise ValueError("Missing color picker")
        items = "".join(f"<li>{escape(item)}</li>" for item in m.features)
        badge = (f'<span class="piano-material"><svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" '
                 f'fill="none" stroke="currentColor"><path d="M8 1.5 14 4v4c0 3-3 5.2-6 6.5C5 13.2 2 11 2 8V4z"/></svg>'
                 f'<bdi lang="en" dir="ltr">{BADGE}</bdi></span>')
        features = f'<div class="piano-features"><h2>المواصفات والملحقات</h2>{badge}<ul>{items}</ul></div>'
        panel,n = re.subn(r'<p class="product-description">.*?</p>', features,panel,count=1,flags=re.S)
        if n != 1:
            raise ValueError("Missing product description")
        product_schema = schema_tag({"@type":"Product","url":BASE+m.route,"name":m.ar,"alternateName":m.en,
            "description":description,"color":COLOR,"size":SIZE,"image":[BASE+path for path in photos],
            "additionalProperty":{"@type":"PropertyValue","name":"Material marking","value":BADGE},
            "offers":{"@type":"Offer","url":BASE+m.route,"price":m.price,"priceCurrency":"USD"}})
        dest = out / m.slug
        dest.mkdir(exist_ok=True)
        page = head(replace_once(template,orig,panel),m.route,m.ar,description,
                    product_schema+breadcrumb((COLLECTION_AR,COLLECTION_URL),(m.ar,m.route)),cover,m.dimensions[0])
        if m.slug == "smart-sink-2027":
            price_sheet = asset(out, "smart-sink-prices.css", SMART_PRICE_CSS.encode())
            page = page.replace(HEAD_ANCHOR, HEAD_ANCHOR+f'\n<link rel="stylesheet" href="{price_sheet}">', 1)
        (dest / "index.html").write_text(page)

    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap = out / "sitemap.xml"
    tree = ET.parse(sitemap)
    for m in SINKS:
        ET.SubElement(ET.SubElement(tree.getroot(),f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+m.route
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
