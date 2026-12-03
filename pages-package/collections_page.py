"""Publish the collections index from the existing storefront layout."""

from html import escape, unescape
import json
from pathlib import Path
import re

from home_showcase import asset

COLLECTIONS = re.compile(r'<section class="panel" id="collections"[^>]*>.*?</section>', re.S)
NAV = re.compile(r'<nav class="nav"[^>]*>.*?</nav>', re.S)
HEADER = re.compile(r'<header class="top">.*?</header>', re.S)
SHARE_OPTIONS = re.compile(r'data-share-pages="([^"]*)"')
URL = "https://saad1910.com/collections/"
TITLE = "المجموعات | شركة سعد شيخ الحدادين"


CARD_GRID = re.compile(r'<div class="collections category-list collection-groups">(.*?)</div>', re.S)
CARD_LINK = re.compile(r'(<a href="/([a-z-]+)/"[^>]*>)(.*?)(</a>)', re.S)
SHOWROOM_PHOTO = "/assets/plaiting-cover.webp"
MOTIFS = {
    "basin-mixers": "M9 35h13m-10 0V15a9 9 0 0 1 18 0v5h-5m3 5v3",
    "java-mix": "M8 11h7v7H8zm13 0h7v7h-7zm13 0h7v7h-7zM14 25h7v7h-7zm13 0h7v7h-7z",
    "encastre": "M11 9h26v26H11zm13 8a6 6 0 1 0 0 12 6 6 0 1 0 0-12m0 1v5",
    "washbasins": "M7 25h34m-29 0 2 10h20l2-10M11 41h26M20 24V10a5 5 0 0 1 10 0v4h-3",
    "smart-showers": "M11 12h26l2 5H9zm5 11-2 5m10-5v5m8-5 2 5M14 34l-1 3m11-3v3m10-3 1 3",
    "kitchen-mixers": "M7 38h15M12 38V12a8 8 0 0 1 8-8h8a8 8 0 0 1 8 8v7m-5 0h10m-5 4v5",
    "kitchen-sinks": "M8 12h32v24H8zm4 4h24v16H12zm12 8a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 1 0 0-3.4",
    "toilets": "M9 10h11v18H9zm8 18h23c0 6-7 11-15 11s-14-4-16-11m9 10-2 4h19",
    "jacuzzis-bathtubs": "M7 25h34m-29 0 3 12h18l3-12M16 20c-4-4 4-5 0-10m8 10c-4-4 4-5 0-10m8 10c-4-4 4-5 0-10",
    "accessories": "M17 16h14l2 24H15zm6 0V8h12m-12 5h6M19 30h10",
}
ARROW = ('<svg class="showroom-arrow" width="18" height="18" viewBox="0 0 24 24" '
         'aria-hidden="true" focusable="false"><path d="M19 12H5m6-6-6 6 6 6"/></svg>')
SHOWROOM_CSS = """
#collections .collection-showroom {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  row-gap: 7px;
}
#collections .collection-showroom > .showroom-link {
  position: relative;
  display: grid;
  grid-template-columns: 39px minmax(0, 1fr) 21px;
  align-items: center;
  align-content: center;
  gap: 12px;
  min-height: 60px;
  margin: 0;
  padding: 8px 13px;
  border: 1px solid #6f56394d;
  border-radius: 12px;
  background: linear-gradient(110deg, #292217, #211d18 51%, #1b1916);
  text-align: start;
  touch-action: manipulation;
  transition: background-color 140ms ease, border-color 140ms ease,
              box-shadow 140ms ease, transform 140ms ease;
}
#collections .showroom-link::after { content: none; }
#collections .showroom-link.showroom-group-start { margin-block-start: 10px; }
.showroom-copy { position: relative; z-index: 1; display: grid; min-width: 0; gap: 2px; }
.showroom-copy > strong {
  color: #f3ebdd;
  font-size: clamp(.91rem, 3.9vw, 1.03rem);
}
.showroom-copy > .collection-english { color: #c9bbaa; font-size: .79rem; }
.showroom-mark {
  display: grid;
  width: 39px;
  height: 39px;
  place-items: center;
  border-radius: 9px;
  border: 1px solid #b68b563d;
  color: #dab07b;
  background: linear-gradient(145deg, #493724, #201a15);
}
.showroom-mark svg { width: 28px; height: 28px; }
.showroom-mark path, .showroom-arrow path {
  fill: none; stroke: currentColor; stroke-width: 1.55;
  stroke-linecap: round; stroke-linejoin: round;
}
.showroom-arrow { z-index: 1; color: #dfb583; justify-self: end; }
#collections .collection-showroom > .showroom-feature {
  grid-template-columns: minmax(0, 1fr) 22px;
  isolation: isolate;
  overflow: hidden;
  min-height: 140px;
  margin-block-end: 4px;
  padding: 18px 16px;
  border-color: #926b4299;
  background: radial-gradient(ellipse at 75% 15%, #3b2b1d, #201812 63%, #110f0d);
}
.showroom-feature .showroom-copy { width: 68%; gap: 7px; }
.showroom-feature .showroom-copy > .collection-brand-title {
  color: #f2ca91;
  max-width: 11ch;
  font-size: clamp(1.31rem, 5.3vw, 2rem);
  line-height: 1.02;
}
.showroom-feature .showroom-copy > .collection-brand-caption { font-size: .87rem; }
.showroom-feature .showroom-feature-photo {
  position: absolute;
  inset-block: 0;
  inset-inline-end: 0;
  width: 44%;
  height: 100%;
  object-fit: cover;
  object-position: 58% 64%;
  mask-image: linear-gradient(to right, #000 0 77%, transparent 100%);
}
.showroom-feature .showroom-arrow {
  align-self: end;
  width: 25px;
  height: 25px;
  padding: 4px;
  border: 1px solid #b68b5688;
  border-radius: 50%;
  background: #14100ccc;
}
#collections .showroom-link:focus-visible {
  outline: 2px solid #f4d0a1;
  outline-offset: 2px;
}
#collections .showroom-link:active {
  border-color: #e4b578;
  box-shadow: inset 0 0 0 1px #e4b57855, inset 0 -12px 30px #94622a34;
  transform: translateY(1px);
}
@media (hover: hover) {
  #collections .showroom-link:hover {
    border-color: #bb8b55;
    box-shadow: inset 0 0 0 1px #e4b57822;
  }
}
@media (prefers-reduced-motion: reduce) {
  #collections .showroom-link { transition: none; }
  #collections .showroom-link:active { transform: none; }
}
"""


def showroom_cards(section):
    def restyle_grid(match):
        def row(link):
            opening, slug, copy, closing = link.groups()
            title = f'<span class="showroom-copy">{copy}</span>'
            if slug == "mixers":
                opening = opening.replace('class="', 'class="showroom-link showroom-feature ', 1)
                photo = (f'<img class="showroom-feature-photo" src="{SHOWROOM_PHOTO}" width="570" height="715" '
                         'alt="" decoding="async">')
                return opening + photo + title + ARROW + closing
            group_start = " showroom-group-start" if slug in {"kitchen-mixers", "toilets"} else ""
            if 'class="' in opening:
                opening = opening.replace('class="', f'class="showroom-link{group_start} ', 1)
            else:
                opening = opening[:-1] + f' class="showroom-link{group_start}">'
            mark = ('<span class="showroom-mark" aria-hidden="true"><svg viewBox="0 0 48 48" focusable="false">'
                    f'<path d="{MOTIFS[slug]}"/></svg></span>')
            return opening + mark + title + ARROW + closing

        cards, count = CARD_LINK.subn(row, match[1])
        if count != len(MOTIFS) + 1:
            raise ValueError(f"Expected {len(MOTIFS) + 1} showroom links, found {count}")
        return '<div class="collections category-list collection-groups collection-showroom">' + cards + '</div>'

    revised, count = CARD_GRID.subn(restyle_grid, section)
    if count != 1:
        raise ValueError("Expected one collections grid to use the showroom layout")
    return revised


def publish_collections(output):
    home = (output / "index.html").read_text()
    head, body = home.split("</head>", 1)
    section = COLLECTIONS.search(body)[0].replace(' data-nosnippet hidden', '')
    section = section.replace('href="#top-10"', 'href="/#top-10"')
    section = showroom_cards(section)
    if not (output / SHOWROOM_PHOTO.lstrip("/")).is_file():
        raise ValueError("Missing showroom image")
    showroom_css = asset(output, "collections-showroom.css", SHOWROOM_CSS.encode())
    section = section.replace('<h2 data-screen-heading>المجموعات</h2>',
                              '<h1 data-screen-heading>المجموعات</h1>', 1)
    header = HEADER.search(body)[0]
    options = json.loads(unescape(SHARE_OPTIONS.search(header)[1]))
    share_options = {"collections": {"path": "/collections/", "title": TITLE, "label": "مشاركة المجموعات"}}
    share_options["home"] = options["home"]
    header = SHARE_OPTIONS.sub(
        f'data-share-pages="{escape(json.dumps(share_options, ensure_ascii=False), quote=True)}"',
        header,
        count=1,
    )
    header = header.replace('id="brand-since">', 'id="brand-since" hidden>')
    header = header.replace('aria-label="العودة للرئيسية" hidden>›</a>',
                            'aria-label="العودة للرئيسية">رجوع</a>')
    nav = NAV.search(body)[0].replace('href="#collections"', 'href="/collections/" aria-current="page"')

    # Load the same styles in the same order, with no storefront loading overlay.
    head = re.sub(r'<script\b(?![^>]*store-analytics)[^>]*>.*?</script>', '', head, flags=re.S)
    head = re.sub(r'<style>html\[data-store-(?:intro|loading)\].*?</style>', '', head, flags=re.S)
    head = re.sub(r' media="print" data-store-style><noscript>[^<]*<link[^>]*></noscript>', '>', head)
    head = re.sub(r'<link rel="preload"[^>]*>', '', head)
    head = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', head, count=1)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*',
                  r'\g<1>تصفّح مجموعات الأدوات الصحية في متجر شركة سعد شيخ الحدادين.', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:title|twitter:title)" content=")[^"]*', r'\g<1>' + TITLE, head)
    head = head.replace('href="https://saad1910.com/"', f'href="{URL}"')
    head = head.replace('property="og:url" content="https://saad1910.com/"', f'property="og:url" content="{URL}"')

    head += f'\n<link rel="stylesheet" href="{showroom_css}">\n'

    share_path, = re.findall(r'<script src="(/assets/storefront-share-[^"]+\.js)" defer>', body)
    share = (output / share_path.lstrip('/')).read_text().replace(
        'if (currentEdition?.ids.includes(current)',
        'if (typeof currentEdition !== "undefined" && currentEdition?.ids.includes(current)', 1)
    index_script = asset(output, "collections-index.js", (
        share + '\n' + Path(__file__).with_name("collections_index.js").read_text()
    ).encode())
    navigation = asset(output, "collections-return.js",
                       Path(__file__).with_name("collections_return.js").read_bytes())

    dialog, = re.findall(r'<dialog\b[^>]*data-share-dialog[^>]*>.*?</dialog>', body, re.S)
    header = header.replace('href="#home"', 'href="/#home"')
    nav = re.sub(r'href="#(home|favorites|cart)"', r'href="/#\1"', nav)
    page = (head + '</head>\n<body>\n<div class="app">' + header
            + '<main>' + section + '</main>' + nav + '</div>' + dialog
            + f'<script defer src="{index_script}"></script>\n</body>\n</html>\n')

    return_pages = {output / "index.html"}
    return_pages.update(output / href.strip("/") / "index.html"
                        for href in re.findall(r'href="(/[a-z-]+/)"', section))
    for file in output.rglob("index.html"):
        if file.relative_to(output).parts[0] == "admin":
            continue
        original = file.read_text()
        document = NAV.sub(lambda match: re.sub(r'href="/?#collections"', 'href="/collections/"', match[0]), original)
        document = re.sub(r'(<a\b[^>]*\bid="back"[^>]*\bhref=")/#collections"', r'\g<1>/collections/"', document)
        if file in return_pages:
            tag = f'<script defer src="{navigation}"></script>\n'
            if "</body>" in document:
                document = document.replace("</body>", tag + "</body>", 1)
            else:
                document += tag
        if document != original:
            file.write_text(document)

    destination = output / "collections" / "index.html"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(page)
    sitemap = output / "sitemap.xml"
    sitemap.write_text(sitemap.read_text().replace("</urlset>", f"<url><loc>{URL}</loc></url></urlset>", 1))
