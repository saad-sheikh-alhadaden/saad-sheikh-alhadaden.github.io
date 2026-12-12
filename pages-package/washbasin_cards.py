"""Publish the approved Washbasins & Vanities entry cards; preserve existing filters."""
import re

from home_showcase import asset

PANEL = re.compile(r'<section class="panel" id="washbasins"[^>]*>.*?</section>', re.S)
PICS = {
    "cabinet-luxury": ("cabinet", "cabinet-v20-black-gold-90x50.webp", 1229, 1536),
    "porcelain": ("porcelain", "round-wall-hung-basin-white.webp", 790, 988),
    "granite-basins": ("granite", "granite-black-gray-60x50-black-with-gray-veining-01.webp", 790, 988),
    "decorative-vessel-basins": ("vessel", "b6-decorative-vessel-basin-black-and-gold-signed-01.webp", 790, 988),
}
DESCRIPTIONS = {"all": "عرض الجميع", "small": "حمامات الضيوف", "medium": "المقاس القياسي", "large": "مساحات واسعة"}
HERO = "piega-freestanding-basin-white-03.webp"
COLLECTION = "freestanding-pedestal-basins"
CARD = re.compile(r'<a href="/(' + '|'.join(PICS) + r')/">(<strong>.*?</small>)</a>', re.S)
FILTER = re.compile(r'(<button class="option" type="button" data-vanity-band="(all|small|medium|large)" aria-pressed=")false(">)((?:(?!</button>).)*)(</button>)', re.S)
FEATURE = re.compile(r'<a class="velato-feature" href="/freestanding-pedestal-basins/">.*?</a>', re.S)

CSS = """
#washbasins .washbasin-category-grid {gap:8px;grid-template-columns:repeat(2,minmax(0,1fr))}
#washbasins .washbasin-category-grid > .washbasin-subcard {
 position:relative;display:grid;grid-template-columns:minmax(0,1fr) clamp(36px,13vw,78px) clamp(9px,3.8vw,22px);
 align-items:center;gap:3px;box-sizing:border-box;min-width:0;min-height:clamp(63px,15.4vw,112px);
 padding:5px clamp(4px,1.3vw,12px);border:1px solid #81674a;border-radius:12px;
 background:linear-gradient(125deg,#191817,#1b1916);color:#fbf1e4;text-align:right;
}
#washbasins .washbasin-category-grid > .washbasin-subcard::after {content:none}
#washbasins .washbasin-subcopy {min-width:0}
#washbasins .washbasin-subcopy strong {display:block;line-height:1.28;font-size:clamp(10px,2.95vw,18px)}
#washbasins .washbasin-subcopy small {display:block;margin-top:3px;color:#c7b9aa;line-height:1.24;font-size:clamp(8px,2.15vw,12px)}
#washbasins .washbasin-subarrow {
 width:100%;aspect-ratio:1;display:grid;place-items:center;border-radius:50%;
 color:#dfb987;background:#93704433;font:700 clamp(10px,2.8vw,16px)/1 sans-serif;
}
#washbasins .washbasin-thumb {position:relative;display:block;width:100%;aspect-ratio:1;overflow:hidden}
#washbasins .washbasin-thumb img {
 position:absolute;display:block;max-width:none;height:auto;margin:0;
}
#washbasins .washbasin-thumb--cabinet img {
 width:155%;left:-27%;top:-90%;
 clip-path:polygon(21% 55%,47% 54%,47% 49%,51% 49%,51% 54%,74% 54%,77% 55%,77% 80%,21% 80%);
}
#washbasins .washbasin-thumb--porcelain img {
 width:120%;left:-10%;top:-35%;
 clip-path:polygon(12% 51%,37% 40%,38% 28%,48% 31%,55% 36%,65% 32%,78% 39%,87% 45%,90% 51%,88% 58%,80% 64%,73% 68%,71% 75%,70% 85%,64% 88%,49% 87%,31% 83%,27% 75%,24% 66%);
}
#washbasins .washbasin-thumb--granite img {
 width:146%;left:-23%;top:-73%;
 clip-path:polygon(19% 62%,23% 58%,23% 55%,29% 54%,31% 56%,40% 54%,40% 48%,44% 47%,48% 49%,48% 55%,55% 52%,69% 58%,80% 62%,80% 75%,71% 76%,44% 85%,25% 77%,20% 73%);
}
#washbasins .washbasin-thumb--vessel img {
 width:130%;left:-15%;top:-65%;
 transform:scale(.78);transform-origin:50% 66%;
 clip-path:polygon(7% 58%,10% 54%,19% 50%,31% 48%,45% 47%,58% 47%,74% 49%,84% 52%,91% 56%,91% 62%,87% 70%,83% 78%,76% 82%,49% 85%,29% 83%,16% 80%,12% 71%);
}
#washbasins .washbasin-bands > .options {
 display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(3px,1.2vw,9px);overflow:visible;
}
#washbasins .washbasin-bands .option {
 display:flex;flex-direction:column;justify-content:center;align-items:center;gap:4px;
 box-sizing:border-box;min-width:0;min-height:clamp(46px,12vw,76px);margin:0;padding:5px 2px;
 border:1px solid #554b3c;border-radius:clamp(7px,2.2vw,15px);
 background:#1b1916;color:#f6eee3;text-align:center;white-space:normal;
}
#washbasins .washbasin-bands .option .washbasin-band-label {font-size:clamp(9px,2.75vw,16px);line-height:1.22}
#washbasins .washbasin-bands .option small {color:#bfa486;font-size:clamp(7px,2vw,12px);line-height:1.22}
#washbasins .washbasin-bands .option[aria-pressed="true"] {
 color:#fff1df;border-color:#deb880;background:#33271c;box-shadow:0 0 0 1px #d5aa734d,0 0 12px #b9874838;
}
#washbasins .washbasin-band-check {display:none;color:#edc590;margin-inline-end:.24em}
#washbasins .option[aria-pressed="true"] .washbasin-band-check {display:inline}
#washbasins .washbasin-pedestal-hero {
 position:relative;isolation:isolate;overflow:hidden;display:grid;align-items:center;min-height:clamp(163px,49vw,320px);
 margin-top:14px;border:1px solid #96775a;border-radius:12px;
 background:linear-gradient(120deg,#1d1915,#30251d);color:#fff3e5;text-decoration:none;
}
#washbasins .washbasin-pedestal-picture {
 position:absolute;z-index:-1;inset:0 0 0 auto;width:55%;height:100%;object-fit:cover;object-position:56% 39%;
 -webkit-mask-image:linear-gradient(to right,transparent,#000 22%);mask-image:linear-gradient(to right,transparent,#000 22%);
}
#washbasins .washbasin-pedestal-copy {
 justify-self:left;width:54%;box-sizing:border-box;padding:12px clamp(8px,4vw,31px);
 display:grid;justify-items:start;gap:5px;text-align:left;direction:ltr;
}
#washbasins .washbasin-pedestal-copy strong {font-size:clamp(12px,4.35vw,25px);line-height:1.22;color:#fff4e8}
#washbasins .washbasin-pedestal-copy bdi {font-size:clamp(8px,2.7vw,15px);line-height:1.22;color:#dfbd9e}
#washbasins .washbasin-pedestal-count {
 background:#9e784228;border:1px solid #9e784269;color:#dec29f;border-radius:5px;padding:2px 6px;font-size:clamp(8px,2.35vw,13px);
}
#washbasins .washbasin-pedestal-open {
 margin-top:5px;border:1px solid #b9966b;border-radius:999px;color:#ebcfa8;padding:4px 8px;font-size:clamp(9px,2.6vw,14px);
}
#washbasins :is(.washbasin-subcard,.washbasin-bands .option,.washbasin-pedestal-hero):focus-visible {
 outline:2px solid #edc792;outline-offset:3px;
}
"""

def install_washbasin_cards(output):
    page = output / "washbasins/index.html"
    html = page.read_text(encoding="utf-8")
    collection = (output / COLLECTION / "index.html").read_text(encoding="utf-8")
    panel = re.search(r'<section\b[^>]*\bid="' + COLLECTION + r'"[^>]*>.*?</section>', collection, re.S)
    count = len(set(re.findall(r'href="/([a-z0-9-]+-freestanding-basin)/"', panel[0]))) if panel else 0
    if not count:
        raise ValueError("Missing models for the pedestal-basin feature")
    for filename in (HERO, *(pic[1] for pic in PICS.values())):
        if not (output / "assets" / filename).is_file():
            raise ValueError(f"Missing washbasin card image: {filename}")

    def category(match):
        key, copy = match.groups()
        style, filename, width, height = PICS[key]
        return (f'<a class="washbasin-subcard" href="/{key}/"><span class="washbasin-subcopy">{copy}</span>'
                f'<span class="washbasin-thumb washbasin-thumb--{style}"><img src="/assets/{filename}" '
                f'width="{width}" height="{height}" decoding="async" alt=""></span>'
                '<span class="washbasin-subarrow" aria-hidden="true">‹</span></a>')

    def band(match):
        start, key, end, label, close = match.groups()
        label = {"small": 'حتى <bdi dir="ltr">60 cm</bdi>',
                 "large": '<bdi dir="ltr">81 cm</bdi> وأكثر'}.get(key, label)
        return (start + ("true" if key == "all" else "false") + end +
                '<span class="washbasin-band-label"><span class="washbasin-band-check" aria-hidden="true">✓</span>' +
                label + f'</span><small>{DESCRIPTIONS[key]}</small>' + close)

    def enhance(match):
        body = match[0]
        body = body.replace('<div class="collections category-list">', '<div class="collections category-list washbasin-category-grid">', 1)
        body, cards = CARD.subn(category, body)
        body, bands = FILTER.subn(band, body)
        body = body.replace('class="vanity-filter"', 'class="vanity-filter washbasin-bands"', 1)
        hero = (f'<a class="washbasin-pedestal-hero" href="/{COLLECTION}/">'
                f'<img class="washbasin-pedestal-picture" src="/assets/{HERO}" width="790" height="988" alt="" decoding="async">'
                '<span class="washbasin-pedestal-copy"><strong dir="rtl">مغاسل برميل ديكور</strong>'
                '<bdi lang="en" dir="ltr">Freestanding Pedestal Basin</bdi>'
                f'<span class="washbasin-pedestal-count" dir="rtl">{count} موديلات حصرية</span>'
                '<span class="washbasin-pedestal-open" dir="rtl">استكشف التشكيلة <span aria-hidden="true">‹</span></span></span></a>')
        body, banners = FEATURE.subn(lambda _: hero, body)
        if (cards, bands, banners) != (4, 4, 1):
            raise ValueError(f"Unexpected washbasin card shape: {cards}, {bands}, {banners}")
        return body

    html, updated = PANEL.subn(enhance, html)
    if updated != 1:
        raise ValueError("Expected one washbasin panel")
    if "</head>" in html:
        insert = html.index("</head>")
    else:
        app = html.index('<div class="app">')
        style = html.rfind("</style>", 0, app)
        if style == -1:
            raise ValueError("Expected an implicit washbasin document head")
        insert = style + len("</style>")
    css_path = asset(output, "washbasin-entry-cards.css", CSS.encode("utf-8"))
    html = html[:insert] + f'\n<link rel="stylesheet" href="{css_path}">\n' + html[insert:]
    page.write_text(html, encoding="utf-8")
