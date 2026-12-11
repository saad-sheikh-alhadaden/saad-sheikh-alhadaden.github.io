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
KITCHEN_ACCESSORIES = "/kitchen-accessories/"
KITCHEN_ACCESSORIES_AR = "ملحقات المجلى"
KITCHEN_ACCESSORIES_EN = "Kitchen Sink Accessories"
KITCHEN_ACCESSORIES_TITLE = KITCHEN_ACCESSORIES_AR + " | شركة سعد شيخ الحدادين"
KITCHEN_ACCESSORIES_CARD = (
    f'<a class="collection-wide collection-kitchen-extra" href="{KITCHEN_ACCESSORIES}">'
    '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M3 11h18l-2 9H5l-2-9Zm1 3h16m-12 0 1 6m3-6v6m4-6-1 6M6 11V8a2 2 0 0 1 4 0v3m5 0V7h4v4m-2-4V4h3"/>'
    f'</svg><strong>{KITCHEN_ACCESSORIES_AR}</strong>'
    f'<small class="collection-english"><bdi lang="en" dir="ltr">{KITCHEN_ACCESSORIES_EN}</bdi></small></a>'
)



GRID = re.compile(r'(<div class="collections category-list collection-groups">)(.*?)</div>', re.S)
CARD = re.compile(r'<a href="/([a-z-]+)/"[^>]*>.*?</a>', re.S)
KITCHEN_MARKS = {
    "kitchen-mixers": '<path d="M3 21h18m-12 0V8a5 5 0 0 1 10 0v3h-3V8a2 2 0 0 0-4 0v13m3 0v-5h4m-1-2v2"/>',
    "kitchen-sinks": '<rect x="2" y="8" width="20" height="12" rx="2"/><rect x="4.5" y="10.5" width="9" height="7" rx="1.5"/><path d="M12 8V5a2 2 0 0 1 4 0v1h-2m2 5h3m-3 2h3m-3 2h3m-3 2h3"/><circle cx="9" cy="14" r=".7"/>',
}
LAYOUT_CSS = """
#collections .collection-groups > .collection-divider { border:0; grid-column:1/-1; height:1px; margin:9px 2px 6px; background:linear-gradient(to left,#a47e4912,#a47e4975,#a47e4912); }
#collections .collection-groups > .collection-label {
 grid-column:1/-1; display:flex; align-items:center; gap:11px; margin:9px 0 1px;
 color:#dfbf90; font-size:12px; font-weight:650; line-height:1.55; padding-inline:2px; min-width:0;
}

#collections .collection-groups > .collection-kitchen {
 margin:12px 0 3px; justify-content:center; gap:13px;
 color:#dfbf90; font-family:Georgia,"Times New Roman",serif;
 font-size:clamp(14px,4vw,17px); font-weight:400; letter-spacing:.24em; line-height:1.3;
}
#collections .collection-groups > .collection-kitchen span {display:block;text-indent:.24em;}
#collections .collection-groups > .collection-kitchen::before,
#collections .collection-groups > .collection-kitchen::after {
 content:""; height:1px; flex:1 1 0; min-width:0;
 background:linear-gradient(to right,#a47e4912,#a47e4980);
}
#collections .collection-groups > .collection-kitchen::after {transform:scaleX(-1);}

#collections .collection-groups > a:nth-of-type(n+5) {margin-top:0;}
#collections .collection-groups > a.collection-wide {
 grid-column:1/-1; min-height:53px; height:auto; padding:9px 17px;
 text-align:start; align-items:flex-start; border-color:#614c31; position:relative;
 background:linear-gradient(105deg,#1c1a17,#252019); padding-inline-end:47px;
}
#collections .collection-groups > a.collection-wide::after {
 content:"←"; position:absolute; inset-inline-end:17px; top:50%; transform:translateY(-50%); font-size:18px; color:#cfa979;
}
#collections .collection-groups > a.collection-kitchen-card {
 min-height:102px; gap:4px;
 border:1px solid #806346;
 background: radial-gradient(ellipse at 50% 0%,#72543b42,transparent 58%),
   linear-gradient(148deg,#2c231b,#1b1815 70%);
 box-shadow:inset 0 1px 0 #e1b68222;
}
#collections .collection-groups > a.collection-kitchen-card > .collection-kitchen-mark {
 display:block; justify-self:center; width:24px; height:24px; color:#d5a77e;
 margin-block-end:3px;
}
#collections .collection-groups > a.collection-kitchen-card > strong {
 color:#fcf1e2; line-height:1.3;
}
#collections .collection-groups > a.collection-kitchen-card > small {
 color:#d9b795; font-size:.8rem;
}
#collections .collection-groups > a.collection-kitchen-card:focus-visible {
 outline:2px solid #efcfa5; outline-offset:3px;
}
#collections .collection-groups > a.collection-kitchen-extra {
 min-height:54px; grid-template-columns:24px minmax(0,1fr);
 align-items:center; column-gap:11px; row-gap:1px; border-color:#6f5941;
 background:#211c17; color:#f5e8d7; padding-block:8px;
}
#collections .collection-groups > a.collection-kitchen-extra > svg {
 grid-row:1/3; width:23px; height:23px; color:#d5a77e;
}
#collections .collection-groups > a.collection-kitchen-extra > strong {grid-column:2;line-height:1.25}
#collections .collection-groups > a.collection-kitchen-extra > small {
 grid-column:2; color:#c8aa89; font-size:.72rem; line-height:1.25;
}
#collections .collection-groups > a.collection-kitchen-extra:focus-visible {
 outline:2px solid #efcfa5; outline-offset:3px;
}
#collections .collection-groups > a.collection-paired-tone > strong {
 color:#fcf4e7; font-weight:700;
}
#collections .collection-groups > a.collection-paired-tone > small.collection-english {
 color:#d8b990; font-weight:450;
}
#collections .collection-groups > a.collection-wide--bath {
 color:#f3e5d1; border-color:#856746;
 background:radial-gradient(ellipse at 98% 0%,#59442d3d,transparent 64%),linear-gradient(115deg,#201c18,#29231d);
}
#collections .collection-groups > a.collection-wide--bath > small { color:#d7bc98; }
#collections .collection-groups > a.collection-wide--bath::after { color:#cdae86; }
#collections .collection-groups > a.collection-wide--bath:focus-visible {
 outline:2px solid #e4c69d; outline-offset:3px;
}
#collections .collection-groups > a.collection-wide--concealed {
 min-height:76px; margin-block-start:2px; padding-block:12px;
 border-color:#a17c52; color:#fae8d0;
 background: radial-gradient(ellipse at 98% 0%,#553c2890,transparent 66%),#241d17;
}
#collections .collection-groups > a.collection-wide--concealed > strong {
 font-size:clamp(1rem,4.35vw,1.22rem); line-height:1.26;
}
#collections .collection-groups > a.collection-wide--concealed > small { color:#dac0a0; }
#collections .collection-groups > a.collection-wide--concealed:focus-visible {
 outline:2px solid #efcfa5; outline-offset:3px;
}
"""


def arrange_collection_cards(section):
    def arrange(match):
        cards = {card[1]: card[0] for card in CARD.finditer(match[2])}
        mix = ("mixers", "java-mix", "basin-mixers", "mixer-sets")
        bath = ("washbasins", "smart-showers", "toilets", "accessories")
        kitchen = ("kitchen-mixers", "kitchen-sinks")
        if set(cards) != set((*mix, "encastre", *bath, "jacuzzis-bathtubs", *kitchen)):
            raise ValueError("Unexpected cards in the standalone collection grid")
        jacuzzi = cards["jacuzzis-bathtubs"].replace(
            "<a href=", '<a class="collection-wide collection-wide--bath" href=', 1
        )
        concealed = cards["encastre"].replace(
            "<a href=", '<a class="collection-wide collection-wide--concealed" href=', 1
        )
        concealed = concealed.replace(
            '<small class="collection-english">', '<small class="collection-english">شاورات، مغاسل وتواليت · ', 1
        )
        return match[1] + "\n" + "\n".join((
            *(cards[key] for key in mix),
            concealed,
            '<hr class="collection-divider" aria-hidden="true">',
            *(cards[key].replace("<a href=", '<a class="collection-paired-tone" href=', 1)
              for key in bath),
            jacuzzi,
            '<h2 class="collection-label collection-kitchen" lang="en" dir="ltr"><span>KITCHEN</span></h2>',
            *(cards[key].replace("<a href=", '<a class="collection-kitchen-card" href=', 1)
              .replace("><strong>", '><svg class="collection-kitchen-mark" aria-hidden="true" '
                       'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.45" '
                       'stroke-linecap="round" stroke-linejoin="round">' + KITCHEN_MARKS[key] + '</svg><strong>', 1)
              for key in kitchen),
            KITCHEN_ACCESSORIES_CARD,
        )) + "\n</div>"

    section, count = GRID.subn(arrange, section)
    if count != 1:
        raise ValueError("Expected one standalone collection grid")
    return section


HOME_GRID_START = '<div class="block"><h2>اكتشف عالم <bdi lang="en" dir="ltr">SAAD</bdi></h2>'
HOME_GRID = re.compile(re.escape(HOME_GRID_START) + GRID.pattern, re.S)
HOME_LAYOUT_CSS = LAYOUT_CSS.replace("#collections .collection-groups", "#home .block > .collection-groups")


def arrange_home_collection_cards(document):
    document, count = HOME_GRID.subn(
        lambda match: HOME_GRID_START + arrange_collection_cards(match[0][len(HOME_GRID_START):]),
        document,
    )
    if count != 1:
        raise ValueError("Expected one visible homepage collection grid")
    return document.replace("</head>", f"<style>{HOME_LAYOUT_CSS}</style>\n</head>", 1)


def publish_collections(output):
    home = (output / "index.html").read_text()
    head, body = home.split("</head>", 1)
    section = COLLECTIONS.search(body)[0].replace(' data-nosnippet hidden', '')
    section = section.replace('href="#top-10"', 'href="/#top-10"')
    section = section.replace('<h2 data-screen-heading>المجموعات</h2>',
                              '<h1 data-screen-heading>المجموعات</h1>', 1)
    section = arrange_collection_cards(section)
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
    page = (head + f'<style>{LAYOUT_CSS}</style>\n' + '</head>\n<body>\n<div class="app">' + header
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
        if file == output / "index.html":
            document = arrange_home_collection_cards(document)
        if document != original:
            file.write_text(document)

    # The Jacuzzi collection has its own address and shares the standard storefront dialog.
    jacuzzi = output / "jacuzzis-bathtubs" / "index.html"
    if jacuzzi.exists():
        jacuzzi_path = "/jacuzzis-bathtubs/"
        share_label = "مشاركة قسم الجاكوزي وأحواض الاستحمام"
        share_title = "جاكوزي وأحواض استحمام | شركة سعد شيخ الحدادين"
        button, = re.findall(r'<button\b[^>]*data-share-page\s[^>]*>.*?</button>', header, re.S)
        fixed_options = {"home": {"path": jacuzzi_path, "title": share_title, "label": share_label}}
        button = SHARE_OPTIONS.sub(
            f'data-share-pages="{escape(json.dumps(fixed_options, ensure_ascii=False), quote=True)}"',
            button,
            count=1,
        ).replace('مشاركة المتجر', share_label)
        css = re.search(r'<link rel="stylesheet" href="(/assets/storefront-share-[^"]+\.css)"', head)[1]
        js = asset(output, "jacuzzi-collection-share.js", share.encode())
        document = jacuzzi.read_text()
        document, changed = re.subn(
            r'<a\b[^>]*id="back"[^>]*>.*?</a>',
            lambda m: '<div class="share-actions">' + button + m[0] + '</div>',
            document,
            count=1,
        )
        if changed != 1:
            raise ValueError("Missing Jacuzzi collection back link")
        document = document.replace("</head>", f'<link rel="stylesheet" href="{css}">\n</head>', 1)
        dialog_markup = dialog.replace("مشاركة المتجر", share_label)
        document = document.replace("</body>", f'{dialog_markup}\n<script defer src="{js}"></script>\n</body>', 1)
        jacuzzi.write_text(document)

    destination = output / "collections" / "index.html"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(page)
    publish_kitchen_accessories(output, page)
    sitemap = output / "sitemap.xml"
    sitemap.write_text(sitemap.read_text().replace("</urlset>", f"<url><loc>{URL}</loc></url></urlset>", 1))

def publish_kitchen_accessories(output, template):
    """Reuse the collections shell while the first accessory models are pending."""
    desc = "ملحقات المجلى في متجر سعد. الموديلات قريباً."
    url = "https://saad1910.com" + KITCHEN_ACCESSORIES
    head, body = template.split("</head>", 1)
    head = head.replace(TITLE, KITCHEN_ACCESSORIES_TITLE)
    head = head.replace(URL, url)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*',
                  lambda m: m[1]+desc, head)
    # This empty page is linked for shoppers, but not submitted for indexing yet.
    head = re.sub(r'<meta name="robots"[^>]*>\n?', "", head)
    head += '<meta name="robots" content="noindex,follow">\n'
    head += """<style>
    .kitchen-accessory-intro {max-width:36rem;margin:10px auto 30px;padding:24px 12px;text-align:center}
    .kitchen-accessory-intro h1 {margin:0;color:#f5e8d7;font-size:clamp(1.55rem,6vw,2.4rem)}
    .kitchen-accessory-intro .kitchen-accessory-en {display:block;margin:.45rem 0 1.15rem;color:#c8aa89}
    .kitchen-accessory-intro p {margin:0 auto;width:fit-content;padding:.6rem 1rem;color:#e4d7c6;
      border-top:1px solid #705638}
    </style>"""
    replacement = ('<section class="panel" id="collections">'
                   f'<div class="kitchen-accessory-intro"><h1 data-screen-heading>{KITCHEN_ACCESSORIES_AR}</h1>'
                   f'<small class="kitchen-accessory-en" lang="en" dir="ltr">{KITCHEN_ACCESSORIES_EN}</small>'
                   '<p>الموديلات قريباً.</p></div></section>')
    body, count = COLLECTIONS.subn(lambda _: replacement, body, count=1)
    if count != 1:
        raise ValueError("Missing kitchen accessories shell")
    back = re.compile(r'(<a\b[^>]*\bid="back"[^>]*\bhref=")[^"]+"')
    body, count = back.subn(lambda m:m[1]+'/collections/"', body, count=1)
    if count != 1:
        raise ValueError("Missing kitchen accessories back link")
    share = {"path": KITCHEN_ACCESSORIES, "title": KITCHEN_ACCESSORIES_TITLE, "label": "مشاركة ملحقات المجلى"}
    options = escape(json.dumps({"collections": share, "home": share}, ensure_ascii=False), quote=True)
    body = SHARE_OPTIONS.sub(lambda _: f'data-share-pages="{options}"', body, count=1)
    dest = output / KITCHEN_ACCESSORIES.strip("/") / "index.html"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(head + '</head>' + body)
