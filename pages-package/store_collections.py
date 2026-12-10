"""Install the storefront collection grid and copper SAAD artwork."""

from html import escape
import json
from pathlib import Path
import re

from home_showcase import HOME, SOURCE, asset
from saad_social_icons import TIKTOK, WHATSAPP
from stand_toilets import JACUZZI_GROUP, JACUZZI_SOURCE, bilingual_card_name, catalog_card, jacuzzi_styles

BRANDING = Path(__file__).with_name("branding")
SITE_URL = "https://saad1910.com"
BRAND_NAME = "شركة سعد شيخ الحدادين"

GROUPS = (
    ("mixers", "خلاطات فاخرة", "Trend of Mixers"),
    ("java-mix", "أطقم خلاطات JAVA MIX", "Mixer Sets"),
    ("basin-mixers", "خلاطات مغسلة", "Basin Mixers"),
    ("mixer-sets", "أطقم خلاطات", "MIXER SETS"),
    ("encastre", "خلاطات دفن", "Encastre"),
    ("washbasins", "المغاسل والكبائن", "Basins & Vanities"),
    ("smart-showers", "الشاورات الذكية", "Smart Shower"),
    ("kitchen-mixers", "خلاطات مجلى", "Kitchen Mixers"),
    ("kitchen-sinks", "مجالي مطبخ", "Kitchen Sinks"),
    ("toilets", "كراسي تواليت", "Toilets"),
    ("jacuzzis-bathtubs", "جاكوزي وأحواض استحمام", "Jacuzzis & Bathtubs"),
    ("accessories", "إكسسوار حمام", "Bathroom Accessories"),
)
CARD_LABELS = {
    "basin-mixers": "خلاطات المغسلة",
    "kitchen-mixers": "خلاطات المجلى",
    "kitchen-sinks": "أحواض المجلى",
    "jacuzzis-bathtubs": "جاكوزي وأحواض حمام",
    "accessories": "إكسسوارات الحمام",
}
NEW_GROUPS = {"jacuzzis-bathtubs", "kitchen-sinks", "mixer-sets"}

HOME_GRID_HEADING = '<div class="block"><h2>المجموعات</h2>'
GRID = re.compile(
    r'(<section\b[^>]*\bid="collections"[^>]*>(?:(?!</section>).)*?'
    rf'|{HOME_GRID_HEADING})'
    r'<div class="collections category-list">(.*?)</div>',
    re.S,
)
GUIDES = re.compile(r'<a href="/(?:kitchen-mixers|bathroom-fixtures)-damascus/">.*?</a>')
HEADER_MARK = re.compile(
    r'src="/?assets/saad-gold-mark\.webp" width="1089" height="996"'
)
CORE_STYLE = re.compile(r'href="(/assets/storefront-[0-9a-f]+\.css)"')
NAV_STYLE = re.compile(r'href="(/assets/storefront-navigation-[0-9a-f]+\.css)"')
SOCIAL_TAG = re.compile(r'<meta (?:property="og:|name="twitter:)[^>]+>\n?')
SOCIAL_LINKS = (
    ("فيسبوك", "https://www.facebook.com/saad.trading.company/",
     '<path fill="currentColor" d="M14 22v-9h3l.5-3.5H14V7.3c0-1 .3-1.6 1.7-1.6h2V2.6C17.3 2.5 16.3 2.4 15 2.4c-2.8 0-4.7 1.7-4.7 4.8v2.3H7V13h3.3v9z"/>'),
    ("إنستغرام", "https://www.instagram.com/saad.trading.company/",
     '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.7"/>'
     '<circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.7"/>'
     '<circle cx="17.4" cy="6.8" r="1.1" fill="currentColor"/>'),
    ("قناة واتساب", "https://whatsapp.com/channel/0029Vb6xXK7Au3aRO57X2U20", WHATSAPP),
    ("TikTok", "https://www.tiktok.com/@saad.1910.944881127", TIKTOK),
    ("بينتريست", "https://www.pinterest.com/saadsheikhalhadaden/",
     '<circle cx="12" cy="12" r="9.3" fill="none" stroke="currentColor" stroke-width="1.6"/>'
     '<path fill="currentColor" d="M8.2 21.1c.7-1 1.2-2.3 1.4-3.4l1.5-6.2s-.4-.7-.4-1.6c0-1.5.8-2.6 1.8-2.6.9 0 1.3.6 1.3 1.4 0 .9-.6 2.2-.9 3.4-.2 1 .5 1.8 1.4 1.8 1.8 0 3-2.3 3-4.5 0-1.8-1.1-3.1-3.4-3.1-2.6 0-4.2 1.9-4.2 4.1 0 .7.2 1.3.5 1.7l-.3 1.1c-.1.3-.3.4-.5.3-1.4-.5-2-1.9-2-3.4 0-2.6 2.2-5.5 6.7-5.5 3.6 0 5.9 2.5 5.9 5.2 0 3.6-2 6.3-5 6.3-1 0-2-.5-2.4-1.1l-.7 2.7c-.3 1.1-1 2.4-1.7 3.3z"/>'),
)

COLLECTION_CSS = """
.collections.collection-groups { row-gap: 8px; }
.collection-groups > :nth-child(4n+5),
.collection-groups > :nth-child(4n+6) { margin-block-start: 14px; }
.category-list.collection-groups > a {
  display: grid;
  align-content: center;
  min-width: 0;
  min-height: 74px;
  gap: 4px;
  padding: 10px;
  font-size: .925rem;
  line-height: 1.35;
}
.category-list.collection-groups > a::after { content: none; }
.category-list.collection-groups > .collection-brand-card {
  gap: 3px;
  border-color: #9c79555e;
}
.collection-brand-card .collection-brand-title {
  color: #f0c992;
  font-size: clamp(1.02rem, 3.8vw, 1.48rem);
  line-height: 1.16;
}
.category-list.collection-groups > .collection-brand-card--trend {
  background: radial-gradient(ellipse at 75% 0%, #9d71383d, transparent 75%), #242019;
  border-color: #ba945da8;
}
.collection-brand-card--trend .collection-brand-title {
  color: #efd6aa;
  font-size: clamp(1.02rem, 4vw, 1.52rem);
  font-weight: 700;
  line-height: 1.2;
}
.collection-brand-card--trend .collection-brand-title bdi {
  font-family: Georgia, "Times New Roman", serif;
  letter-spacing: .055em;
}
.collection-brand-card--trend .collection-brand-caption {
  color: #dfcdb4;
}
.collection-brand-card--java .collection-brand-title {
  font-weight: 800;
  letter-spacing: .075em;
}
.collection-brand-card .collection-brand-caption {
  color: #f3ebdd;
  font-size: .79rem;
  font-weight: 500;
  line-height: 1.3;
}
.collection-brand-card .collection-brand-detail {
  color: #d7be98;
  font-size: .72rem;
  font-weight: 400;
  line-height: 1.25;
}
.collection-groups .collection-english, .collection-title-en {
  color: var(--muted);
  font-size: .875rem;
  font-weight: 400;
}
.store-guide-footer {
  margin: 20px 18px 0;
  padding-block: 12px 16px;
  border-top: 1px solid var(--edge);
  color: var(--muted);
  font-size: .875rem;
}
.store-guide-footer h2 {
  margin: 0;
  font-size: inherit;
  font-weight: 600;
}
.store-guide-footer a {
  display: flex;
  align-items: center;
  width: fit-content;
  min-height: 44px;
  text-underline-offset: .2em;
}
.store-social {
  margin-top:14px;
  padding-top:14px;
  border-top:1px solid var(--edge);
}
.store-social-links { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); justify-items:center; gap:4px; }
.store-social-links a { justify-content:center; width:44px; color:#cfa581; }
.store-social-links svg { width:21px; height:21px; }
.collection-title-en { display: block; margin-bottom: 20px; }
.collection-empty .action { width: fit-content; padding-inline: 16px; }
.collection-empty.mixer-sets-collection {
  max-width: 720px; margin: 0 auto; padding: 28px clamp(16px,5vw,36px);
  text-align: center;
}
.mixer-sets-collection .collection-title-en {
  color: #e2bd91; margin-bottom: 22px;
}
.mixer-sets-intro {
  padding: clamp(20px,7vw,38px); border: 1px solid #8e6d4c;
  border-radius: 17px; color: #f0dfc8;
  background: radial-gradient(ellipse at 85% 0%,#58402966,transparent 65%),#231c15;
}
.mixer-sets-intro p { margin: 0 0 10px; line-height: 1.65; }
.mixer-sets-intro .mixer-sets-caption { color: #c9b297; font-size: .88rem; }
.mixer-sets-intro .action { margin: 10px auto 0; min-height: 44px; }
"""


def collection_card(slug, arabic, english):
    href = f"/{slug}/"
    if slug == "mixers":
        return (
            f'<a href="{href}" class="collection-brand-card collection-brand-card--trend">'
            '<strong class="collection-brand-title" lang="ar" dir="rtl">مجوهرات <bdi lang="en" dir="ltr">SAAD</bdi></strong>'
            '<small class="collection-brand-caption" lang="ar">الخلاطات الفاخرة</small></a>'
        )
    if slug == "java-mix":
        return (
            f'<a href="{href}" class="collection-brand-card collection-brand-card--java">'
            '<strong class="collection-brand-title"><bdi lang="en" dir="ltr">JAVA MIX</bdi></strong>'
            '<small class="collection-brand-caption" lang="ar">أطقم خلاطات للبيت كامل</small>'
            '<small class="collection-brand-detail" lang="ar"><bdi dir="ltr">5</bdi> قطع بكل موديل</small></a>'
        )
    if slug == "mixer-sets":
        return (f'<a href="{href}"><strong>{escape(arabic)}</strong>'
                '<small class="collection-english" lang="ar">من علامات أخرى</small></a>')
    if slug == "basin-mixers":
        return (f'<a href="{href}"><strong>{escape(CARD_LABELS[slug])}</strong>'
                '<small class="collection-english" lang="ar">موديلات '
                '<bdi lang="en" dir="ltr">MINI</bdi> و<bdi lang="en" dir="ltr">TOP</bdi></small></a>')
    label = escape(CARD_LABELS.get(slug, arabic))
    return (f'<a href="{href}"><strong>{label}</strong>'
            f'<small class="collection-english"><bdi lang="en" dir="ltr">'
            f'{escape(english)}</bdi></small></a>')


def collection_grid(match):
    cards = "\n".join(collection_card(*group) for group in GROUPS)
    heading = match[1]
    if heading == HOME_GRID_HEADING:
        heading = '<div class="block"><h2>اكتشف عالم <bdi lang="en" dir="ltr">SAAD</bdi></h2>'
    return f'{heading}<div class="collections category-list collection-groups">\n{cards}\n</div>'


def guides_footer(match):
    home = match[0]
    source_grid = GRID.search(home)
    if source_grid is None:
        return home
    links = "\n".join(GUIDES.findall(source_grid[2]))
    if not links:
        return home
    socials = "\n".join(
        f'<a href="{url}" aria-label="{label}"><svg viewBox="0 0 {size} {size}" aria-hidden="true">{icon}</svg></a>'
        for label, url, icon in SOCIAL_LINKS
        for size in (16 if icon in (WHATSAPP, TIKTOK) else 24,)
    )
    footer = (
        '<footer class="store-guide-footer"><nav aria-labelledby="store-guide-title">'
        '<h2 id="store-guide-title">أدلة التسوّق</h2>\n'
        f'{links}\n</nav>'
        '<nav class="store-social" aria-labelledby="store-social-title">'
        '<h2 id="store-social-title">تابعوا <bdi lang="en" dir="ltr">SAAD</bdi></h2>'
        f'<div class="store-social-links">{socials}</div></nav></footer>'
    )
    return home.removesuffix("</section>") + footer + "</section>"


def bath_card_dimensions(product):
    raw_sizes = list(product.get("size_prices") or ())
    if not raw_sizes and product.get("size"):
        raw_sizes = [product["size"]]
    if not raw_sizes:
        return ""
    sizes = [re.sub(r"\s*[xX×]\s*", " × ", size.strip()) for size in raw_sizes]
    labels = "".join(f'<bdi lang="en" dir="ltr">{escape(size)} CM</bdi>' for size in sizes)
    height = re.match(r"^(\d+) CM\b", product.get("specifications", {}).get("الارتفاع", ""))
    if height:
        labels += (f'<span class="bath-card-height" lang="ar" dir="rtl">ارتفاع '
                   f'<bdi lang="en" dir="ltr">{height[1]} CM</bdi></span>')
    return f'<div class="bath-card-dimensions" dir="ltr" role="group" aria-label="المقاسات">{labels}</div>'


def write_new_group(output, group, styles, mark, icons, share_image):
    slug, arabic, english = group
    title = f"{arabic} | {BRAND_NAME}"
    description = f"مجموعة {arabic} لدى {BRAND_NAME}."
    search_title, search_description = title, description
    robots = ""
    page_class = ""
    subtitle = f'<bdi lang="en" dir="ltr" class="collection-title-en">{escape(english)}</bdi>'
    if slug == JACUZZI_GROUP:
        search_title = "جاكوزي وغرف شاور وأحواض استحمام في دمشق | متجر سعد"
        search_description = ("تصفّح جاكوزي مفرد ومزدوج، غرف شاور، بانيوهات وأرضيات شاور من متجر سعد في دمشق. "
                              "قارن المقاسات والمواصفات والأسعار، واطلب مع شحن لجميع المحافظات السورية.")
    url = f"{SITE_URL}/{slug}/"
    style_tags = "\n".join(f'<link rel="stylesheet" href="{style}">' for style in styles)
    content = '<p>قريباً بتلاقوا موديلات هالمجموعة هون.</p><a href="/#contact" class="action">تواصل معنا</a>'
    if slug == "mixer-sets":
        description = "أطقم خلاطات من علامات مختارة، بصناعة إيطالية وصينية لدى متجر سعد."
        search_description = description
        # Discoverable inside the store, but wait to index until products are published.
        robots = '<meta name="robots" content="noindex,follow">'
        page_class = " mixer-sets-collection"
        subtitle = '<span class="collection-title-en" lang="ar">من علامات أخرى</span>'
        content = (
            '<div class="mixer-sets-intro">'
            '<p>أطقم من علامات مختارة، بصناعة إيطالية وصينية.</p>'
            '<p class="mixer-sets-caption">الموديلات وتفاصيل كل طقم بتنضاف هون قريباً.</p>'
            '<a href="/#contact" class="action">استفسر عن الأطقم</a></div>'
        )
    if slug == JACUZZI_GROUP:
        style_tags += f'\n<link rel="stylesheet" href="{jacuzzi_styles(output)}">'
        card_styles = asset(output, "bath-card-dimensions.css", (JACUZZI_SOURCE / "card-dimensions.css").read_bytes())
        style_tags += f'\n<link rel="stylesheet" href="{card_styles}">'
        position_script = asset(output, "jacuzzi-return.js", (JACUZZI_SOURCE / "return.js").read_bytes())
        style_tags += f'\n<script defer src="{position_script}"></script>'
        products = json.loads((JACUZZI_SOURCE / "products.json").read_text())
        cards = []
        paired_rows = {}
        row_labels = {
            "drop-in-bathtubs": "بانيو الأكريليك والصاج",
            "acrylic-shower-trays": "أرضيتا الشاور المربّعة والزاوية",
        }
        for product in products:
            model = product["slug"]
            amounts = [amount for options in product.get("size_prices", {}).values() for amount in options.values()]
            price = f'{min(amounts) if amounts else product["price"]:,}'
            price_label = f'<bdi class="jacuzzi-card-price" dir="ltr">${price}</bdi>'
            if amounts:
                price_label = '<span class="jacuzzi-starting-price">ابتداءً من</span>' + price_label
            card_image = f"/assets/{model}.webp"
            if card_cover := product.get("card_cover"):
                card_image = asset(output, card_cover, (JACUZZI_SOURCE / card_cover).read_bytes())
            card = catalog_card(
                f"/{model}/", card_image, product["ar"],
                bilingual_card_name(product["ar"], product["en"]) + bath_card_dimensions(product), price_label,
            )
            if row := product.get("card_row"):
                paired_rows.setdefault(row, []).append(card)
            else:
                cards.append(card)
        for row, paired_cards in paired_rows.items():
            if len(paired_cards) != 2:
                raise ValueError(f"The comparison row {row} needs both models.")
            cards.append(f'<div class="jacuzzi-pair-row" role="group" aria-label="{escape(row_labels[row])}">'
                         + "".join(paired_cards) + '</div>')
        content = '<div class="jacuzzi-models">' + "".join(cards) + '</div>'
    folder = output / slug
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(search_title)}</title>
<meta name="description" content="{escape(search_description)}">
<link rel="canonical" href="{url}">{robots}
<link rel="icon" type="image/png" sizes="32x32" href="{icons['icon-32.png']}">
<link rel="apple-touch-icon" sizes="180x180" href="{icons['touch-180.png']}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}{share_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="شعار {BRAND_NAME}">
{style_tags}
</head>
<body>
<div class="app">
  <header class="top">
    <a class="brand" href="/" aria-label="{BRAND_NAME}، الرئيسية">
      <img src="{mark}" width="156" height="139" alt="">
      <span class="brand-name">{BRAND_NAME}</span>
    </a>
    <a class="circle" id="back" href="/#collections" aria-label="العودة للمجموعات">رجوع</a>
  </header>
  <main class="panel collection-empty{page_class}">
    <h1>{arabic}</h1>
    {subtitle}
    {content}
  </main>
</div>
</body>
</html>
""", encoding="utf-8")


def install_collections(output):
    mark = asset(output, "saad-copper-mark.webp", (SOURCE / "saad-copper.webp").read_bytes())
    share = asset(output, "saad-brand-share-copper.jpg", (BRANDING / "saad-brand-share-copper.jpg").read_bytes())
    icons = {
        path.name.removeprefix("saad-copper-"): asset(output, path.name, path.read_bytes())
        for path in sorted(BRANDING.glob("saad-copper-*.png"))
    }
    css = asset(output, "store-collections.css", COLLECTION_CSS.encode())
    old_urls = {f"/assets/saad-brand-{name}": url for name, url in icons.items()}
    old_urls["/assets/saad-brand-share-charcoal.jpg"] = share

    def update_brand(document):
        for old_url, url in old_urls.items():
            document = document.replace(old_url, url)
        return HEADER_MARK.sub(f'src="{mark}" width="156" height="139"', document)

    manifest = output / "manifest.webmanifest"
    manifest.write_text(update_brand(manifest.read_text()))
    for page in [*output.rglob("index.html"), output / "404.html"]:
        original = page.read_text()
        document = HOME.sub(guides_footer, update_brand(original), count=1)
        document, grids = GRID.subn(collection_grid, document)
        if page == output / "index.html" and (grids != 2 or 'class="store-guide-footer"' not in document):
            raise ValueError("Expected two collection grids and a homepage guide footer")
        if grids:
            document = document.replace("</head>", f'<link rel="stylesheet" href="{css}">\n</head>', 1)
        if share in document:
            # Link crawlers can read the preview before the inline loading artwork.
            tags = "".join(SOCIAL_TAG.findall(document))
            document = SOCIAL_TAG.sub("", document).replace(
                '<meta charset="utf-8">', '<meta charset="utf-8">\n' + tags, 1
            )
        if document != original:
            page.write_text(document)

    home = (output / "index.html").read_text()
    styles = (CORE_STYLE.search(home)[1], NAV_STYLE.search(home)[1], css)
    for group in GROUPS:
        if group[0] in NEW_GROUPS:
            write_new_group(output, group, styles, mark, icons, share)
