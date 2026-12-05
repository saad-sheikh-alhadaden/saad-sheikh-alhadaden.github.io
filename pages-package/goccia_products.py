"""Publish the separate tall and short Goccia basin mixers."""
from html import escape, unescape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from home_showcase import asset
from meccanica_product import BASE, CATALOG, SCHEMA, TEAM, dump, replace_once

HEAD_ANCHOR = '<meta charset="utf-8">'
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
# Keep saved cart keys stable; only the customer's label changes.
LABELS = {"MATT BLACK": "BLACK"}
FINISH_AR = {label: name for _, label, name, _ in COLORS}
COVERS = {"tall-goccia": ("ROSE GOLD", 4), "goccia": ("GOLD", 5)}

BASIN_PRICE_CSS = """
#basin-mixers .mixer-product-copy > .basin-card-price {
  color: #ffe0aa;
  font-size: clamp(1.13rem, 5.2vw, 1.4rem);
  line-height: 1.25;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}
"""

BASIN_HEIGHT_GROUP_CSS = """
#basin-mixers .basin-height-group {
  display: grid;
  grid-template-rows: auto 1fr;
  min-inline-size: 0;
  gap: 9px;
}
#basin-mixers .basin-height-heading {
  display: grid;
  gap: 2px;
  margin: 0;
  text-align: center;
  font-size: clamp(.85rem, 3.8vw, 1.05rem);
  line-height: 1.3;
  color: #f3e5d4;
}
#basin-mixers .basin-height-heading bdi {
  color: #ddbf8c;
  font-size: clamp(.73rem, 3.2vw, .875rem);
  font-weight: 500;
}
#basin-mixers .basin-height-group > .cabinet-gallery {
  grid-template-columns: minmax(0, 1fr);
}
"""

BASIN_CATEGORY_CSS = """
#basin-mixers .basin-category-choices {
  display:grid; grid-template-columns:minmax(0,1fr); gap:13px;
  max-width:620px; margin:0 auto 20px;
}
#basin-mixers .basin-category-card {
  display:block; min-width:0; overflow:hidden; border:1px solid #6d553c;
  border-radius:15px; background:#211c17; color:#f3e5d4; text-decoration:none;
}
#basin-mixers .basin-category-card:focus-visible {outline:2px solid #e6c499; outline-offset:3px;}
#basin-mixers .basin-category-card img {
  display:block; width:100%; height:auto; aspect-ratio:6/5; object-fit:cover;
  object-position:center 35%; background:#211c17;
}
#basin-mixers .basin-category-card:last-child img {object-position:center 25%;}
#basin-mixers .basin-category-copy {
  display:grid; grid-template-columns:minmax(0,1fr) max-content; gap:4px 12px;
  align-items:center; padding:11px 14px; border-top:1px solid #6d553c;
}
#basin-mixers .basin-category-copy strong {font-size:clamp(.89rem,3.8vw,1.08rem); line-height:1.35;}
#basin-mixers .basin-category-copy bdi {color:#dfbf90; font-size:clamp(.69rem,3.15vw,.91rem);}
#basin-mixers .basin-category-copy bdi::after {content:" ←"; margin-inline-start:.35em; color:#d5a974;}
@media (max-width: 600px) {
  #basin-mixers:has(.basin-category-choices) {padding-block:10px 0;}
  #basin-mixers:has(.basin-category-choices) > .cabinet-heading {
    margin:0 0 clamp(24px, 4svh, 36px);
  }
  #basin-mixers:has(.basin-category-choices) > .cabinet-heading h1 {
    margin:0 0 3px; font-size:clamp(1.13rem, 5vw, 1.5rem); line-height:1.28;
  }
  #basin-mixers:has(.basin-category-choices) > .cabinet-heading p {
    margin:0; color:var(--muted); line-height:1.3; font-size:.84rem;
  }
  #basin-mixers:has(.basin-category-choices) > .cabinet-heading::after {margin-block-start:7px;}
  #basin-mixers .basin-category-choices {gap:9px; margin-block-end:0;}
  #basin-mixers .basin-category-card {
    display:grid; grid-template-columns:minmax(0,1fr) clamp(92px,37%,153px);
    --basin-card-height:clamp(84px, calc(26svh - 62px), 168px);
    min-height:var(--basin-card-height); border-radius:13px;
  }
  #basin-mixers .basin-category-card img {
    grid-area:1/2; width:100%; height:var(--basin-card-height); min-height:0;
    aspect-ratio:auto; object-fit:cover; object-position:center 45%;
  }
  #basin-mixers .basin-category-card:last-child img {object-position:center 37%;}
  #basin-mixers .basin-category-copy {
    grid-area:1/1; grid-template-columns:minmax(0,1fr); align-content:center;
    justify-items:start; gap:4px; padding:9px 11px;
    border-top:0; border-inline-end:1px solid #6d553c;
  }
  #basin-mixers .basin-category-copy strong {font-size:clamp(.85rem, 3.5vw, 1rem);}
  #basin-mixers .basin-category-copy bdi {font-size:clamp(.7rem, 2.85vw, .81rem);}
}
"""

BASIN_RETURN_JS = """
(() => {
  const section = document.querySelector("[data-basin-height-parent]");
  const back = document.getElementById("back");
  if (!section || !back) return;
  const sync = () => {
    if (!section.hidden) {
      back.href = section.dataset.basinHeightParent;
      back.setAttribute("aria-label", "العودة لخلاطات المغسلة");
    }
  };
  sync();
  addEventListener("hashchange", sync);
  addEventListener("pageshow", sync);
})();
"""

BASIN_HEIGHT_GROUPS = (
    ("tall", "خلاطات مغسلة مرتفعة", "Tall Basin Mixer", ("tall-goccia",)),
    ("short", "خلاطات مغسلة قصيرة", "Short Basin Mixer", ("goccia",)),
)

SWATCH_CSS = """
.product-info > .goccia-finish-heading {
  margin: 15px 0 7px;
  font-weight: 700;
}
.product-info .goccia-swatches {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 4px;
  max-width: 430px;
  margin: 0 0 17px;
  padding: 0;
}
.product-info .goccia-swatch {
  appearance: none;
  min-height: 60px;
  min-width: 0;
  display: grid;
  justify-items: center;
  align-content: center;
  gap: 5px;
  padding: 4px 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  color: inherit;
  font: inherit;
  cursor: pointer;
}
.product-info .goccia-dot {
  display: block;
  width: 29px;
  height: 29px;
  border-radius: 50%;
  border: 1px solid #6f5b44;
  background: var(--store-finish);
}
.product-info .goccia-swatch > bdi {
  font-size: clamp(.58rem, 2.8vw, .75rem);
  line-height: 1.15;
  white-space: nowrap;
}
.product-info .goccia-swatch[aria-pressed="true"] .goccia-dot {
  outline: 2px solid currentColor;
  outline-offset: 3px;
}
.product-info .goccia-swatch[aria-pressed="true"] > bdi { font-weight: 800; }
.product-info .goccia-swatch:focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }
"""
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
            head = head.replace(HEAD_ANCHOR, HEAD_ANCHOR + f'\n<meta {attr}="{key}" content="{escape(value, quote=True)}">', 1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]+"', lambda m:m[1]+BASE+route+'"', head, count=1)
    if photo:
        head = re.sub(r'(<link rel="preload" as="image" href=")[^"]+"', lambda m:m[1]+photo+'"',head,count=1)
    head = SCHEMA.sub("", head)
    return head.replace(HEAD_ANCHOR, HEAD_ANCHOR+"\n"+schemas, 1)+sep+body


def install_goccia(out):
    collection_source = out / "mixers/index.html"
    product_source = out / "solaris/index.html"
    starter = product_source.read_text()
    catalog_path, = CATALOG.findall(starter)
    source = (out / catalog_path.lstrip("/")).read_text()
    media = {}
    swatch_css = asset(out, "goccia-swatches.css", SWATCH_CSS.encode())
    share = {COLLECTION: {"path": COLLECTION_URL, "title": f"{AR} | {TEAM}", "label": "مشاركة القسم"}}
    records = {}
    for position, (slug, ar, en, price, angles, description) in enumerate(MODELS):
        route = f"/{slug}/"
        default, cover_angle = COVERS[slug]
        if cover_angle not in angles:
            raise ValueError(f"{slug} cover must belong to its own model")
        media[slug] = {}
        for k, label, _, _ in COLORS:
            paths = {angle: asset(out, f"{slug}-{k}-{pos+1}.webp",
                                  (MEDIA / f"{k}-{angle:02}.webp").read_bytes())
                     for pos, angle in enumerate(angles)}
            order = (cover_angle, *(a for a in angles if a != cover_angle)) if label == default else angles
            media[slug][label] = [paths[a] for a in order]
        images = {label: paths[0] for label, paths in media[slug].items()}
        records[slug] = {"listOrder": 0.1+position/10, "listPath": route, "listLabel": f"{ar} · {en}",
                         "name": f"{ar} · {en}", "search": f"{AR} {ar} {en.lower()} كروم أسود ذهبي روز غولد chrome matt black gold rose gold",
                         "category": COLLECTION, "price": price, "defaultColor": default, "images": images,
                         "colorLabels": LABELS, "favoriteKey": f"saad-{slug}-favorite"}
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

    cards = {}
    for slug, ar, en, price, *_ in MODELS:
        default, _ = COVERS[slug]
        cover = media[slug][default][0]
        cards[slug] = (f'<a class="hero mixer-product" href="/{slug}/"><img width="790" height="988" '
                     f'src="{cover}" alt="{ar} · {FINISH_AR[default]}" decoding="async" loading="lazy">'
                     f'<div class="mixer-product-copy"><strong>{ar}</strong>'
                     f'<small><bdi lang="en" dir="ltr">{en}</bdi></small> <span class="basin-card-price" dir="ltr">${price}</span></div></a>')
    listed_slugs = [slug for _, _, _, slugs in BASIN_HEIGHT_GROUPS for slug in slugs]
    if len(listed_slugs) != len(cards) or set(listed_slugs) != set(cards):
        raise ValueError("Each basin mixer must belong to exactly one height group")
    def header(ar, en):
        return (f'<header class="cabinet-heading"><h1 data-screen-heading>{ar}</h1>'
                f'<p lang="en" dir="ltr">{en}</p></header>')

    def collection_data(route, name, en, description, paths):
        return schema_tag({"@type":"CollectionPage","url":BASE+route,"name":name,
            "alternateName":en,"description":description,
            "mainEntity":{"@type":"ItemList","numberOfItems":len(paths),"itemListElement":[
                {"@type":"ListItem","position":i,"url":BASE+path}
                for i,path in enumerate(paths,1)]}})

    def category_page(route, panel, ar, description, schemas, photo, css_path):
        document = collection_source.read_text()
        document = replace_once(document, get_panel(document, "mixers"), panel)
        document = personalize_head(document, route, f"{ar} | {TEAM}", description, schemas, photo)
        if route != COLLECTION_URL:
            document = replace_once(document, f'data-screen="{route.strip("/")}"', f'data-screen="{COLLECTION}"')
        document = document.replace(HEAD_ANCHOR, HEAD_ANCHOR+
                                    f'\n<link rel="stylesheet" href="{css_path}">', 1)
        destination = out / route.strip("/") / "index.html"
        destination.parent.mkdir(exist_ok=True, parents=True)
        return destination, document

    group_routes = {key:f"{COLLECTION_URL}{key}/" for key, *_ in BASIN_HEIGHT_GROUPS}
    product_parents = {slug:group_routes[key] for key, _, _, slugs in BASIN_HEIGHT_GROUPS for slug in slugs}
    price_css = asset(out, "basin-card-prices.css", BASIN_PRICE_CSS.encode())
    category_css = asset(out, "basin-category-choices.css", BASIN_CATEGORY_CSS.encode())
    return_js = asset(out, "basin-section-return.js", BASIN_RETURN_JS.encode())
    return_tag = f'<script defer src="{return_js}"></script>\n'
    choices = []
    for key, ar, en, slugs in BASIN_HEIGHT_GROUPS:
        route = group_routes[key]
        cover_slug = slugs[0]
        cover = media[cover_slug][COVERS[cover_slug][0]][0]
        loading = 'fetchpriority="high"' if key == "tall" else 'loading="lazy"'
        choices.append(
            f'<a class="basin-category-card" href="{route}"><img width="790" height="988" '
            f'src="{cover}" alt="" decoding="async" {loading}>'
            f'<span class="basin-category-copy"><strong>{ar}</strong>'
            f'<bdi lang="en" dir="ltr">{en}</bdi></span></a>'
        )
        description = f"تصفّح {ar} من متجر سعد، وقارن الموديلات والألوان والأسعار."
        panel = (f'<section class="panel" id="{COLLECTION}" data-basin-height-parent="{COLLECTION_URL}">'
                 f'{header(ar,en)}<div class="cabinet-gallery">'
                 f'{"".join(cards[slug] for slug in slugs)}</div></section>')
        schemas = (collection_data(route,ar,en,description,[f"/{slug}/" for slug in slugs])+
                   breadcrumb((AR,COLLECTION_URL),(ar,route)))
        dest, document = category_page(route,panel,ar,description,schemas,cover,price_css)
        def section_share(match):
            options = json.loads(unescape(match[1]))
            options[COLLECTION] = {"path":route,"title":f"{ar} | {TEAM}","label":"مشاركة القسم"}
            return 'data-share-pages="' + escape(dump(options), quote=True) + '"'
        document, count = re.subn(r'data-share-pages="([^"]*)"', section_share, document, count=1)
        if count != 1:
            raise ValueError("Missing basin section share menu")
        # Shared storefront code sets the default back target; override it only on this section.
        document = document.replace("</body>", return_tag+"</body>", 1) if "</body>" in document else document + return_tag
        dest.write_text(document)

    category = (f'<section class="panel" id="{COLLECTION}">{header(AR,EN)}'
                f'<div class="basin-category-choices">{"".join(choices)}</div></section>')
    collection_schema = (collection_data(COLLECTION_URL,AR,EN,INTRO,list(group_routes.values()))+
                         breadcrumb((AR,COLLECTION_URL)))
    dest, document = category_page(COLLECTION_URL,category,AR,INTRO,collection_schema,None,category_css)
    new_category = (dest, document)

    groups = "".join(
        f'<div class="basin-height-group" role="region" aria-labelledby="{key}-basin-mixer">'
        f'<h2 id="{key}-basin-mixer" class="basin-height-heading">{ar}'
        f'<bdi lang="en" dir="ltr">{en}</bdi></h2>'
        f'<div class="cabinet-gallery">{"".join(cards[slug] for slug in slugs)}</div></div>'
        for key, ar, en, slugs in BASIN_HEIGHT_GROUPS
    )
    category = (f'<section class="panel" id="{COLLECTION}"><header class="cabinet-heading">'
                f'<h1 data-screen-heading>{AR}</h1><p lang="en" dir="ltr">{EN}</p></header>'
                f'<div class="cabinet-gallery">{groups}</div></section>')
    collection_schema = schema_tag({"@type":"CollectionPage","url":BASE+COLLECTION_URL,
        "name":AR,"alternateName":EN,"description":INTRO,
        "mainEntity":{"@type":"ItemList","numberOfItems":len(cards),"itemListElement":[
            {"@type":"ListItem","position":i,"url":BASE+f"/{m[0]}/"} for i,m in enumerate(MODELS,1)]}})
    document = collection_source.read_text()
    document = replace_once(document, get_panel(document, "mixers"), category)
    document = personalize_head(document, COLLECTION_URL, f"{AR} | {TEAM}", INTRO,
                                collection_schema+breadcrumb((AR,COLLECTION_URL)))
    price_css = asset(out, "basin-card-prices.css", (BASIN_PRICE_CSS + BASIN_HEIGHT_GROUP_CSS).encode())
    document = document.replace(HEAD_ANCHOR, HEAD_ANCHOR +
                                f'\n<link rel="stylesheet" href="{price_css}">', 1)
    (out / COLLECTION).mkdir(exist_ok=True)
    (out / COLLECTION / "index.html").write_text(document)

    template = product_source.read_text()
    orig = get_panel(template, "solaris")
    for slug, ar, en, price, _, description in MODELS:
        route = f"/{slug}/"
        default, _ = COVERS[slug]
        photo = media[slug][default][0]
        cover_label = f"{ar} · {FINISH_AR[default]} · 1"
        panel = orig.replace('id="solaris"', f'id="{slug}"').replace("خلاط مغسلة سيلاريس", ar)
        panel = panel.replace("Solaris Basin Mixer", en).replace("$200", f"${price}")
        panel = re.sub(r'<img\b[^>]*fetchpriority="high">', f'<img width="790" height="988" src="{photo}" '
                       f'alt="{cover_label}" decoding="async" fetchpriority="high">', panel, count=1)
        panel = re.sub(r'<span class="velato-origin"[^>]*>.*?</span>|<div class="milano-price-row">.*?</div>', "", panel, flags=re.S)
        thumbs = "".join(
            f'<button type="button" data-gallery-color="{label}" data-gallery-src="{path}" data-width="790" data-height="988" '
            f'aria-label="{ar} · {name} · {i+1}" aria-pressed="{str(label==default and i==0).lower()}"'
            f'{" hidden" if label!=default else ""}><img width="790" height="988" src="{path}" alt="" loading="lazy" decoding="async"></button>'
            for _,label,name,_ in COLORS for i,path in enumerate(media[slug][label]))
        panel = re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)',lambda m:m[1]+thumbs+m[2],panel,count=1,flags=re.S)
        panel = re.sub(r'<nav class="catalog-trail"[^>]*>.*?</nav>',"",panel,count=1,flags=re.S)
        panel = replace_once(panel, '<p class="category">خلاطات المغاسل</p>', f'<p class="category"><a href="{COLLECTION_URL}">{AR}</a></p>')
        panel = re.sub(r'<p class="product-description">.*?</p>', "", panel,count=1,flags=re.S)
        panel, desc_inserted = re.subn(
            r'(</div>\s*</section>)$', lambda m: f'<p class="product-description">{escape(description)}</p>' + m[1],
            panel, count=1)
        if desc_inserted != 1:
            raise ValueError("Missing Goccia description location")
        panel = replace_once(panel, '<p>اختر اللون</p>',
            '<p class="goccia-finish-heading" id="goccia-finishes">الألوان المتاحة</p>')
        swatches = "".join(
            f'<button type="button" class="goccia-swatch" data-color="{label}" style="--store-finish:{finish}" '
            f'aria-pressed="{str(label==default).lower()}"><span class="goccia-dot" aria-hidden="true"></span>'
            f'<bdi lang="en" dir="ltr">{LABELS.get(label, label)}</bdi></button>'
            for _,label,_,finish in COLORS)
        panel = re.sub(r'<div class="options"[^>]*>.*?</div>',
            lambda _: '<div class="goccia-swatches" role="group" aria-labelledby="goccia-finishes">'+swatches+'</div>',
            panel,count=1,flags=re.S)
        product = {"@type":"Product","url":BASE+route,"name":ar,"alternateName":en,"description":description,
                   "color":[LABELS.get(c, c) for c in media[slug]],
                   "image":[BASE+photo, *(BASE+path for p in media[slug].values() for path in p if path != photo)],
                   "offers":{"@type":"Offer","url":BASE+route,"price":price,"priceCurrency":"USD"}}
        document = personalize_head(replace_once(template,orig,panel),route,f"{ar} | {TEAM}",description,
                           schema_tag(product)+breadcrumb((AR,COLLECTION_URL),(ar,route)),photo)
        document = document.replace(HEAD_ANCHOR, HEAD_ANCHOR + f'\n<link rel="stylesheet" href="{swatch_css}">', 1)
        (out / slug).mkdir(exist_ok=True)
        (out / slug / "index.html").write_text(document)

    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = out / "sitemap.xml"
    tree = ET.parse(sitemap)
    for route in [COLLECTION_URL, *group_routes.values(), *(f"/{m[0]}/" for m in MODELS)]:
        ET.SubElement(ET.SubElement(tree.getroot(), f"{{{ns}}}url"), f"{{{ns}}}loc").text=BASE+route
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)

    def finish_basin_sections():
        # Kitchen sink pages reuse the original basin and Goccia page shells.
        # Apply basin-only navigation after those independent pages are generated.
        dest, document = new_category
        current = dest.read_text()
        # The kitchen build may have swapped the shared catalogue script meanwhile.
        previous_catalog, = CATALOG.findall(document)
        current_catalog, = CATALOG.findall(current)
        document = document.replace(previous_catalog, current_catalog)
        share_pattern = r'data-share-pages="[^"]*"'
        current_share = re.search(share_pattern, current)[0]
        dest.write_text(re.sub(share_pattern, lambda _:current_share, document, count=1))
        for slug, parent in product_parents.items():
            dest = out / slug / "index.html"
            document = replace_once(dest.read_text(), f'id="{slug}"',
                                    f'id="{slug}" data-basin-height-parent="{parent}"')
            dest.write_text(document.replace("</body>", return_tag+"</body>", 1)
                            if "</body>" in document else document + return_tag)
    return finish_basin_sections
