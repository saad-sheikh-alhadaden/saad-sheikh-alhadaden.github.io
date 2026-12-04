"""Install the kitchen-sinks collection and its product pages."""
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from goccia_products import BASIN_PRICE_CSS, COLORS, HEAD_ANCHOR, breadcrumb, get_panel, personalize_head, schema_tag
from home_showcase import asset
from meccanica_product import BASE, CATALOG, TEAM, dump, replace_once

COLLECTION = "kitchen-sinks"
COLLECTION_AR = "أحواض مجلى"
COLLECTION_EN = "Kitchen Sinks"
COLLECTION_URL = f"/{COLLECTION}/"
COLOR = "BLACK"
BADGE = "CHROME 304"
SIZE = "75x45 cm"
FIVE = "piano-five-key-sink"
PIANO_304 = "piano-five-function-304"
SEVEN = "smart-seven-key-sink-304"
FINISHES = tuple((key, "BLACK" if key == "black" else label,
                  {"chrome": "كروم", "black": "أسود", "gold": "ذهبي", "rose-gold": "روز غولد"}[key], paint)
                 for key, label, _, paint in COLORS)
PRICES = {"CHROME": 125, "BLACK": 125, "GOLD": 150, "ROSE GOLD": 150}
FIVE_DEFAULT = "ROSE GOLD"
PRICES_304 = {"CHROME": 200, "BLACK": 225, "GOLD": 250, "ROSE GOLD": 250}
SEVEN_FINISHES = (*FINISHES[:2], ("gray", "GRAY", "رمادي", "#666769"), *FINISHES[2:])
GRAY_PLACEHOLDER = """<svg xmlns="http://www.w3.org/2000/svg" width="1122" height="1402" viewBox="0 0 1122 1402">
<rect width="1122" height="1402" fill="#22201d"/>
<circle cx="561" cy="602" r="44" fill="#666769" stroke="#b89967" stroke-width="2"/>
<text x="561" y="730" text-anchor="middle" fill="#f3e3c9" font-family="sans-serif" font-size="54" letter-spacing="3">GRAY</text>
<text x="561" y="810" text-anchor="middle" fill="#e1cfb4" font-family="sans-serif" font-size="42" direction="rtl">لا توجد صور لهذا اللون حالياً</text>
</svg>"""
GRAY_CAPTION = "لا توجد صور لهذا اللون حالياً"
PRICES_SEVEN = {"CHROME": 400, "BLACK": 425, "GRAY": 425, "GOLD": 450, "ROSE GOLD": 450}
SEVEN_DEFAULT = "GOLD"
VARIANTS = {FIVE: (FIVE_DEFAULT, PRICES), PIANO_304: ("CHROME", PRICES_304), SEVEN: (SEVEN_DEFAULT, PRICES_SEVEN)}
LARGE_MODELS = {PIANO_304, SEVEN}
INTRO = "تعرّف على أحواض مجلى سمارت وبيانو، بمقاسات وتشطيبات متعددة، ومنها حوض مجلى سمارت بـ7 مفاتيح 304."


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
    Sink(
        FIVE,
        "حوض مجلى بيانو بـ5 مفاتيح",
        "Piano Kitchen Sink with 5 Control Buttons",
        PRICES[FIVE_DEFAULT],
        "piano-five-media",
        (
            "5 مفاتيح للتحكم، لكل وظيفة مفتاح مستقل.",
            "خلاط رئيسي برأس قابل للسحب، وحنفية منفصلة لمياه الشرب.",
            "شلّالان: الشلّال الأيمن لغسل الخضار، والأيسر لغسل الفواكه.",
            "قاعدة لغسل الكاسات، وبجوارها كبسة مخفية لموزّع سائل الجلي.",
            "شاشة تعرض درجة حرارة الماء وتعمل بتدفّقه من دون توصيل كهربائي.",
            "سلّة للخضار، وسلّة للفواكه، ولوح تقطيع خشبي.",
        ),
        ("الحوض مع السلال ولوح التقطيع", "تدفّق الشلّال", "تفاصيل الخلاط والمفاتيح", "الحوض كاملاً"),
        ((1122, 1402),) * 4,
    ),
    Sink(
        PIANO_304,
        "حوض مجلى بيانو 5 حركات 304",
        "Piano Kitchen Sink with 5 Functions (304 Stainless Steel)",
        PRICES_304["CHROME"],
        "piano-304-media",
        (
            "5 وظائف، لكل وظيفة مفتاح تحكّم مستقل.",
            "خلاط رئيسي برأس قابل للسحب، وحنفية منفصلة لمياه الشرب.",
            "شلّالان: الشلّال الأيمن لغسل الخضار، والأيسر لغسل الفواكه.",
            "قاعدة لغسل الكاسات، وبجوارها كبسة مخفية لموزّع سائل الجلي.",
            "شاشة تعرض درجة حرارة الماء وتعمل بتدفّقه من دون توصيل كهربائي.",
            "سلّة للخضار، وسلّة للفواكه، ولوح تقطيع خشبي.",
        ),
        ("الحوض مع الشلّالين والسلال", "الشلّالان داخل الحوض", "تفاصيل قاعدة غسل الكاسات وموزّع سائل الجلي", "أثناء غسل الخضار"),
        ((1122, 1402),) * 4,
    ),
    Sink(
        SEVEN,
        "حوض مجلى سمارت بـ7 مفاتيح 304",
        "Smart Kitchen Sink with 7 Control Buttons (304 Stainless Steel)",
        PRICES_SEVEN[SEVEN_DEFAULT],
        "smart-seven-media",
        (
            "امتياز إيطالي.",
            "7 مفاتيح تحكّم، لكل وظيفة مفتاح مستقل، بالإضافة إلى شلّالين متحرّكين.",
            "خلاط مجلى برأس قابل للسحب، وحنفية منفصلة لمياه الشرب.",
            "شاشة رقمية وإضاءة LED تعملان بتدفّق الماء من دون توصيل كهربائي.",
            "كبسة لموزّع سائل الجلي وقاعدة لغسل الكاسات.",
            "سلّة للخضار، وسلّة للفواكه، ولوح تقطيع خضروات.",
        ),
        ("الحوض مع الشلّال والسلال", "لقطة أمامية للحوض", "ملحقات التحضير ولوح التقطيع",
         "شطف الصحون بالشلّال", "تفاصيل المفاتيح وتدفّق الماء"),
        ((1122, 1402),) * 5,
    ),
)

def sink_material(model):
    return "CHROME 201" if model.slug == FIVE else BADGE


MATERIAL_ICON = (
    '<svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" '
    'fill="none" stroke="currentColor"><path d="M8 1.5 14 4v4c0 3-3 5.2-6 6.5C5 13.2 2 11 2 8V4z"/></svg>'
)


CSS = BASIN_PRICE_CSS.replace("#basin-mixers",f"#{COLLECTION}").replace(
    "> .basin-card-price", "> .sink-card-meta > .basin-card-price"
) + """
#kitchen-sinks .mixer-product-copy > .sink-card-meta {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  grid-auto-flow: row;
  justify-items: start;
  gap: .4rem;
  padding-block-start: .45rem;
}
#kitchen-sinks .sink-card-meta > .sink-card-material {
  display: inline-flex;
  align-items: center;
  gap: .35rem;
  border: 1px solid #a68a5680;
  border-radius: .32rem;
  padding: .18rem .42rem;
  color: #e6ca98;
  background: #d7ae5e16;
  font-size: clamp(.61rem, 2.8vw, .73rem);
  line-height: 1.2;
  letter-spacing: .045em;
  font-weight: 750;
  white-space: nowrap;
}
#kitchen-sinks .sink-card-meta > .sink-card-material { grid-column: 1; grid-row: 1; }
#kitchen-sinks .sink-card-meta > .basin-card-price { display: block; grid-column: 1; grid-row: 2; white-space: nowrap; }

:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-size { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: .45rem; margin: .85rem 0 1rem; direction: rtl; }
:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-size > :is(bdi, .piano-material) {
  display: inline-flex; align-items: baseline; gap: .38em;
  padding: .38em .7em; color: #4a3418; background: #f7eedc;
  border: 1px solid #a68a56; border-radius: .38rem;
  font-size: clamp(.85rem, 3.8vw, 1rem); font-variant-numeric: tabular-nums; white-space: nowrap;
}
:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-size strong { font-weight: 750; }
:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-finish { display: flex; align-items: center; gap: .55rem; margin-block: .9rem; }
:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-finish i { background: #222; width: 1.15rem; height: 1.15rem; border-radius: 50%; border: 1px solid #6f5b44; }
:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-features { border-block-start: 1px solid #b9a485; margin-block-start: 1.3rem; padding-block-start: 1rem; }
:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-features h2 { font-size: 1.18rem; margin: 0 0 .55rem; }
:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-features ul { padding-inline-start: 1.2rem; margin: .85rem 0 0; line-height: 1.75; }
:is(#piano-sink-2027, #smart-sink-2027, #piano-five-key-sink, #piano-five-function-304, #smart-seven-key-sink-304) .piano-size > .piano-material { align-items: center; font-weight: 750; }
"""


def install_kitchen_sinks(out):
    start = out / "tall-goccia/index.html"
    catalog_path, = CATALOG.findall(start.read_text())
    source = (out / catalog_path.lstrip("/")).read_text()
    media = {
        m.slug: [asset(out, f"{m.slug}-{i}.jpg",
                       (Path(__file__).with_name(m.directory) / f"{i}.jpg").read_bytes())
                 for i in range(1, len(m.labels) + 1)]
        for m in SINKS if m.slug not in VARIANTS
    }
    multi_media = {}
    for model in SINKS:
        if model.slug not in VARIANTS:
            continue
        multi_media[model.slug] = {
            label: (
                [asset(out, "smart-seven-gray-no-photo.svg", GRAY_PLACEHOLDER.encode())]
                if key == "gray" and not (Path(__file__).with_name(model.directory) / "gray-1.jpg").is_file()
                else [asset(out, f"{model.slug}-{key}-{i}.jpg",
                            (Path(__file__).with_name(model.directory) / f"{key}-{i}.jpg").read_bytes())
                      for i in range(1, len(model.labels) + 1)]
            )
            for key, label, _, _ in (SEVEN_FINISHES if model.slug == SEVEN else FINISHES)
        }
        media[model.slug] = multi_media[model.slug][VARIANTS[model.slug][0]]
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
        if m.slug in VARIANTS:
            default, prices = VARIANTS[m.slug]
            dims = "80x50" if m.slug in LARGE_MODELS else "75x45"
            search_finishes = "كروم اسود ذهبي روز غولد chrome black gold rose gold"
            if "GRAY" in prices:
                search_finishes += " رمادي gray"
            records[m.slug].update(defaultColor=default, prices=prices,
                                   images={label: paths[0] for label, paths in multi_media[m.slug].items()},
                                   search=f"{COLLECTION_AR} {m.ar} {m.en} {search_finishes} {dims}")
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
        alt_color = {FIVE: "روز غولد", PIANO_304: "كروم", SEVEN: "ذهبي"}.get(m.slug, "أسود")
        cards.append(f'<a class="hero mixer-product" href="{m.route}"><img width="{w}" height="{h}" '
                     f'src="{media[m.slug][0]}" alt="{m.ar} · {alt_color}" decoding="async" loading="eager">'
                     f'<div class="mixer-product-copy"><strong>{m.ar}</strong>'
                     f'<small><bdi lang="en" dir="ltr">{m.en}</bdi></small>'
                     f'<span class="sink-card-meta" dir="ltr">'
                     f'<span class="sink-card-material" lang="en">{MATERIAL_ICON}{sink_material(m)}</span>'
                     f'<span class="basin-card-price" dir="ltr">${m.price}</span></span></div></a>')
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
        selected, prices = VARIANTS.get(m.slug, (COLOR, None))
        size = "80x50 cm" if m.slug in LARGE_MODELS else SIZE
        material = sink_material(m)
        variant_photos = multi_media.get(m.slug, {COLOR: photos})
        panel = orig.replace('id="tall-goccia"', f'id="{m.slug}"').replace("خلاط مغسلة توب غوتشيا", m.ar)
        panel = panel.replace("Tall Mixer Goccia", m.en).replace("$75", f"${m.price}")
        badge = (f'<span class="piano-material">{MATERIAL_ICON}'
                 f'<bdi lang="en" dir="ltr">{material}</bdi></span>')
        panel = replace_once(panel, '<p class="price-tag">',
            f'<p class="piano-size"><bdi lang="en" dir="ltr">Size: <strong>{size}</strong></bdi>{badge}</p><p class="price-tag">')
        panel = re.sub(r'<img\b[^>]*fetchpriority="high">', f'<img width="{w}" height="{h}" src="{cover}" '
                       f'alt="{m.ar} · {m.labels[0]}" decoding="async" fetchpriority="high">', panel, count=1)
        def captions(label):
            if m.slug == SEVEN and label == "GRAY" and len(variant_photos[label]) == 1:
                return (GRAY_CAPTION,)
            if m.slug == FIVE and label != FIVE_DEFAULT:
                return (m.labels[1], m.labels[0], *m.labels[2:])
            return m.labels

        thumbs = "".join(
            f'<button type="button" data-gallery-color="{label}" data-gallery-src="{path}" data-width="{w}" data-height="{h}" '
            f'aria-label="{m.ar} · {label + " · " if prices else ""}{caption}" '
            f'aria-pressed="{str(label==selected and i==0).lower()}"'
            f'{" hidden" if label != selected else ""}><img width="{w}" height="{h}" '
            f'src="{path}" alt="" loading="lazy" decoding="async"></button>'
            for label, paths in variant_photos.items()
            for i,(path,caption,(w,h)) in enumerate(zip(paths,captions(label),m.dimensions[:len(paths)],strict=True)))
        panel = re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)', lambda m:m[1]+thumbs+m[2],panel,count=1,flags=re.S)
        panel = replace_once(panel, '<a href="/basin-mixers/">خلاطات مغسلة</a>', f'<a href="{COLLECTION_URL}">{COLLECTION_AR}</a>')
        if prices:
            swatches = "".join(
                f'<button type="button" class="goccia-swatch" data-color="{label}" style="--store-finish:{paint}" '
                f'aria-pressed="{str(label==selected).lower()}"><span class="goccia-dot" aria-hidden="true"></span>'
                f'<bdi lang="en" dir="ltr">{label}</bdi></button>'
                for _,label,_,paint in (SEVEN_FINISHES if m.slug == SEVEN else FINISHES))
            panel,n = re.subn(r'(<div class="goccia-swatches"[^>]*>).*?</div>',
                              lambda match: match[1]+swatches+'</div>',panel,count=1,flags=re.S)
        else:
            finish = f'<p class="piano-finish"><span>اللون</span><i aria-hidden="true"></i><bdi lang="en" dir="ltr">{COLOR}</bdi></p>'
            panel,n = re.subn(r'<p class="goccia-finish-heading"[^>]*>.*?</p>\s*<div class="goccia-swatches"[^>]*>.*?</div>',
                             finish,panel,count=1,flags=re.S)
        if n != 1:
            raise ValueError("Missing color picker")
        items = "".join(f"<li>{escape(item)}</li>" for item in m.features)
        features = f'<div class="piano-features"><h2>المواصفات والملحقات</h2><ul>{items}</ul></div>'
        panel,n = re.subn(r'<p class="product-description">.*?</p>', features,panel,count=1,flags=re.S)
        if n != 1:
            raise ValueError("Missing product description")
        product = {"@type":"Product","url":BASE+m.route,"name":m.ar,"alternateName":m.en,
            "description":description,"color":COLOR,"size":size,"image":[BASE+path for path in photos],
            "additionalProperty":{"@type":"PropertyValue","name":"Material marking","value":material},
            "offers":{"@type":"Offer","url":BASE+m.route,"price":m.price,"priceCurrency":"USD"}}
        if prices:
            product.update(color=list(prices), image=[BASE+cover]+[BASE+path for paths in variant_photos.values()
                                                                  for path in paths if path != cover and path.endswith(".jpg")],
                           offers=[{"@type":"Offer","name":label,"url":BASE+m.route,
                                    "price":price,"priceCurrency":"USD"} for label, price in prices.items()])
        product_schema = schema_tag(product)
        dest = out / m.slug
        dest.mkdir(exist_ok=True)
        page = head(replace_once(template,orig,panel),m.route,m.ar,description,
                    product_schema+breadcrumb((COLLECTION_AR,COLLECTION_URL),(m.ar,m.route)),cover,m.dimensions[0])
        (dest / "index.html").write_text(page)

    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap = out / "sitemap.xml"
    tree = ET.parse(sitemap)
    for m in SINKS:
        ET.SubElement(ET.SubElement(tree.getroot(),f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+m.route
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
