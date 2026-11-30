"""Install the storefront collection grid and copper SAAD artwork."""

from html import escape
from pathlib import Path
import re

from home_showcase import HOME, SOURCE, asset

BRANDING = Path(__file__).with_name("branding")
SITE_URL = "https://saad1910.com"
BRAND_NAME = "شركة سعد شيخ الحدادين"

GROUPS = (
    ("mixers", "خلاطات فاخرة", "Trend of Mixers"),
    ("java-mix", 'أطقم خلاطات <bdi lang="en" dir="ltr">JAVA MIX</bdi>', "Mixer Sets"),
    ("encastre", "خلاطات دفن", "Encastre"),
    ("kitchen-mixers", "خلاطات مجلى", "Kitchen Mixers"),
    ("washbasins", "المغاسل والكبائن", "Basins & Vanities"),
    ("smart-showers", "الشاورات الذكية", "Smart Shower"),
    ("toilets", "كراسي تواليت", "Toilets"),
    ("jacuzzis-bathtubs", "جاكوزي وأحواض استحمام", "Jacuzzis & Bathtubs"),
    ("kitchen-sinks", "مجالي مطبخ", "Kitchen Sinks"),
    ("accessories", "إكسسوار حمام", "Bathroom Accessories"),
)
NEW_GROUPS = {"jacuzzis-bathtubs", "kitchen-sinks"}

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

COLLECTION_CSS = """
.collections.collection-groups { row-gap: 8px; }
.collection-groups > :nth-child(5),
.collection-groups > :nth-child(6) { margin-block-start: 6px; }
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
.collection-title-en { display: block; margin-bottom: 20px; }
.collection-empty .action { width: fit-content; padding-inline: 16px; }
"""


def collection_grid(match):
    cards = "\n".join(
        f'<a href="/{slug}/"><strong>{arabic}</strong>'
        f'<small class="collection-english"><bdi lang="en" dir="ltr">'
        f'{escape(english)}</bdi></small></a>'
        for slug, arabic, english in GROUPS
    )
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
    footer = (
        '<footer class="store-guide-footer"><nav aria-labelledby="store-guide-title">'
        '<h2 id="store-guide-title">أدلة التسوّق</h2>\n'
        f'{links}\n</nav></footer>'
    )
    return home.removesuffix("</section>") + footer + "</section>"


def write_new_group(output, group, styles, mark, icons, share_image):
    slug, arabic, english = group
    title = f"{arabic} | {BRAND_NAME}"
    description = f"مجموعة {arabic} لدى {BRAND_NAME}."
    url = f"{SITE_URL}/{slug}/"
    style_tags = "\n".join(f'<link rel="stylesheet" href="{style}">' for style in styles)
    folder = output / slug
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{url}">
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
  <main class="panel collection-empty">
    <h1>{arabic}</h1>
    <bdi lang="en" dir="ltr" class="collection-title-en">{escape(english)}</bdi>
    <p>قريباً بتلاقوا موديلات هالمجموعة هون.</p>
    <a href="/#contact" class="action">تواصل معنا</a>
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
