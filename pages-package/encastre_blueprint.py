"""Install the approved concealed category art and deep links by mounting type."""
import re
from home_showcase import asset

ART = {
    "shower": """
<path d="M24 28v-9q0-12 12-12h25a6 6 0 1 1 0 5H36q-6 0-6 7v9m-6-9q0-12 12-12h25"/>
<ellipse cx="25" cy="31" rx="19" ry="5"/><path d="M6 31v2q2 5 19 5t19-5v-2m-30 2h2m5 1h2m5 0h2m5-1h2"/>
<ellipse cx="50" cy="64" rx="13" ry="15"/><circle cx="49" cy="60" r="3"/><circle cx="47" cy="70" r="4"/><path d="M47 74v7m2-18v-6"/>
<path d="M77 26q6-5 11 1t1 11l-4 4 1 17q0 3-3 3t-3-3V41l-4-4q-5-7 1-11Z"/><ellipse cx="82" cy="33" rx="4" ry="5"/><path d="m81 32 1 1m2 1 1 1m-2 2 1-1m-1 27c0 11-2 20-5 31m7-31c-1 13 1 22 4 30m-10-25h10q5-1 5-6t-5-6h-3m-7 6h12"/>
""",
    "basin": """
<ellipse cx="44" cy="37" rx="13" ry="17" transform="rotate(-24 44 37)"/><path d="M38 23q12-8 21 5t1 22l-5 3"/>
<path class="fill" d="M49 32q-2-4-7-2L18 41Q6 48 4 64l9 4q2-12 8-17l27-13q5-2 1-6Z"/><path d="M5 63l8 3m7-16 29-14"/>
<ellipse cx="77" cy="43" rx="14" ry="17" transform="rotate(-16 77 43)"/>
<path d="M73 29q12-5 20 7t1 22l-6 5"/><ellipse cx="76" cy="47" rx="10" ry="12"/>
<path class="fill" d="M66 44q6-6 11-2t4 10l-5 4v17q0 4-4 4t-4-3V57q-6-5-2-13Z"/>
""",
    "toilet": """
<path d="m60 31 24 6q4 1 4 6v36l-9-1-20-6V36q0-5 1-5Z"/><path d="m59 34 22 6q4 1 4 5v32M65 47l5-2q3-1 4 2t-1 5l-4 1q-4 1-4-3Z"/>
<path class="fill" d="M63 59q4-6 10-3t4 9l-5 4v13q0 4-4 4t-4-4V70q-5-4-1-11Z"/>
<path d="M21 20l15-3q6-1 7 6t-5 8l-9 1-1 22q0 5-5 5t-5-4V33l-4 1 3-13 4-1Z"/><ellipse cx="38" cy="24" rx="4" ry="6"/><path d="M19 23l-2 9m5 1v20"/>
<circle cx="30" cy="62" r="11"/><path d="M21 57q9 0 14 2v7l-6 1v5h-6v-8l-3-1v-5m5 14q-1 11-5 24m9-23q1 10 5 22"/>
""",
    "accessory": """
<path d="m37 21 17 6v42L38 79 15 71l-4-5V32l6-6 20-5Zm-19 6 18 7 18-7m-18 7v45M11 38l9-2 8 4 1 12-6 5-11-3m5 6 8 4v9"/>
<path d="M19 23v-5l7-1 3 6m14 1v-7l5 1 3 9m-12-5-2-7-7 1-1 7m8 17 12-5m-8 9v18"/>
<ellipse cx="22" cy="47" rx="4" ry="6" transform="rotate(-15 22 47)"/>
<ellipse cx="47" cy="65" rx="4" ry="7" transform="rotate(-30 47 65)"/>
<path d="M45 59l7-3q4 1 6 6t-1 7l-6 2"/>
<ellipse cx="77" cy="32" rx="12" ry="16" transform="rotate(22 77 32)"/><path d="M72 23q5-4 10-1l8 6q3 3 1 7l-6 4-12-5q-5-3-1-11Z"/><ellipse cx="88" cy="33" rx="4" ry="6" transform="rotate(22 88 33)"/>
<ellipse cx="80" cy="65" rx="10" ry="15" transform="rotate(23 80 65)"/><ellipse cx="81" cy="65" rx="4" ry="7" transform="rotate(23 81 65)"/>
""",
    "wall": """
<path d="M80 14v68m-8-50v28m5-33v39"/>
<path d="M72 39h-9v17h9m-9-11H36q-14 0-17 17l-2 3h7q3-13 12-13h27m-8 4v16q0 4-3 4t-3-4V56"/>
""",
    "ceiling": """
<path d="M12 14h72m-45 0v7h18v-7m-14 7v20m10-20v20m-11 0-12 5h36l-12-5"/><ellipse cx="48" cy="49" rx="22" ry="5"/><path d="m32 59-4 8m12-8-2 8m10-8v8m8-8 2 8m6-8 4 8m-39 4-2 6m11-6-1 6m11-6v6m11-6 1 6m9-6 2 6"/>
""",
    "floor": """
<path d="M32 81V23a10 10 0 0 1 20 0v3h-5v-4a5 5 0 0 0-10 0v59m-11 0h17m-11-41h-6l-3 8v22h5v-9m4-8h8m-14-17-2 6"/>
<path d="M47 47h38m-38 4h38m-35 0q1 12 7 19l10 8v3h18m-20 0H55"/>
""",
}

CATEGORY_ROUTES = (
    ("concealed-shower-mixer", "shower"), ("concealed-basin-mixer", "basin"),
    ("concealed-toilet-mixer", "toilet"), ("concealed-accessory", "accessory"),
)
MOUNTS = (
    ("wall", "تثبيت جداري", "Wall Mounted", "للمغاسل والدوش"),
    ("ceiling", "تثبيت سقفي", "Ceiling Mounted", "للدوش والمصبات"),
    ("floor", "تثبيت أرضي", "Floor Mounted", "للبانيو والمغاسل"),
)
MOUNT_PAGE = "floor-ceiling-wall-mixers"
MOUNT_PRODUCTS = (
    ("st-307840", "wall"), ("st-111000", "ceiling"), ("st-56570", "floor"), ("st-56560", "floor"),
    ("st-w102", "floor"), ("st-w101", "floor"), ("st-0047", "floor"),
)
CSS = """
#encastre .encastre-blueprint-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(7px,2vw,14px)}
#encastre .encastre-blueprint-grid > a.encastre-blueprint-card {
 display:grid;grid-template-columns:clamp(33px,11vw,79px) minmax(0,1fr) 10px;align-items:center;
 gap:clamp(3px,1vw,9px);min-width:0;box-sizing:border-box;min-height:clamp(64px,17vw,106px);
 padding:clamp(4px,1.3vw,12px);border:1px solid #625344;border-radius:clamp(9px,2.4vw,16px);
 background:radial-gradient(ellipse at 86% 20%,#3b302345,transparent 71%),linear-gradient(125deg,#211f1a,#191814);
 text-align:start;color:#fbf2e7;text-decoration:none;
}
#encastre .encastre-blueprint-grid > a::after {content:none}
.encastre-blueprint-copy {min-width:0;display:grid;gap:4px}
.encastre-blueprint-copy strong {font-size:clamp(10px,3vw,18px);line-height:1.26}
.encastre-blueprint-copy bdi {font-size:clamp(8px,2.3vw,14px);line-height:1.23;color:#c8b7a3;text-align:right}
.encastre-blueprint-arrow {color:#dcba83;font-size:clamp(14px,4.2vw,21px);line-height:1;align-self:center;justify-self:center}
.encastre-blueprint-art {display:block;width:100%;height:auto;color:#ba9967;fill:none;stroke:currentColor;stroke-width:1.28;stroke-linecap:round;stroke-linejoin:round}
.encastre-blueprint-art .fill {fill:#221e18}
#encastre .encastre-mounts {
 margin-block:clamp(12px,3.8vw,22px);padding:clamp(7px,2vw,18px);
 border:1px solid #6d5943;border-radius:clamp(10px,3vw,17px);
 background:linear-gradient(137deg,#242119,#1d1b16);text-align:center;
}
#encastre .encastre-mounts h2 {margin:2px 0 3px;color:#faefe1;font-size:clamp(13px,3.9vw,22px);line-height:1.25}
#encastre .encastre-mounts p {margin:0 0 9px;color:#d1b492;font-size:clamp(9px,2.85vw,15px);line-height:1.24}
.encastre-mount-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(4px,1.2vw,9px)}
.encastre-mount-grid > a {
 display:grid;align-items:center;grid-template-columns:clamp(21px,7vw,43px) minmax(0,1fr);gap:3px;
 min-width:0;box-sizing:border-box;padding:clamp(5px,1.2vw,9px) clamp(3px,1.1vw,9px);
 border:1px solid #77634a;border-radius:clamp(7px,1.9vw,12px);
 color:#fff5e8;background:radial-gradient(ellipse at 87% 90%,#59453374,transparent 84%),#2b251e;
 text-align:start;text-decoration:none;
}
.encastre-mount-grid > a > span {min-width:0;display:grid;gap:2px}
.encastre-mount-grid strong {font-size:clamp(9px,2.64vw,16px);line-height:1.2}
.encastre-mount-grid bdi, .encastre-mount-grid small {font-size:clamp(7px,2.04vw,12px);line-height:1.2;color:#d5b68f;text-align:right}
#encastre :is(.encastre-blueprint-card,.encastre-mount-grid a):focus-visible {outline:2px solid #edc58b;outline-offset:3px}
#floor-ceiling-wall-mixers .cabinet-gallery > [id^="mount-"] {scroll-margin-top:115px}
#floor-ceiling-wall-mixers .encastre-mount-reset {display:none;margin:0 0 11px;color:#e3c18f;text-underline-offset:3px}
#floor-ceiling-wall-mixers:has(.cabinet-gallery > [id^="mount-"]:target) .encastre-mount-reset {display:inline-block}
#floor-ceiling-wall-mixers .cabinet-gallery:has(#mount-wall:target) > [data-mount]:not([data-mount="wall"]),
#floor-ceiling-wall-mixers .cabinet-gallery:has(#mount-ceiling:target) > [data-mount]:not([data-mount="ceiling"]),
#floor-ceiling-wall-mixers .cabinet-gallery:has(#mount-floor:target) > [data-mount]:not([data-mount="floor"]) {display:none}

/* Keep the four individual categories primary; the complete sets are a secondary path. */
#encastre .catalog-intro {margin-bottom:14px}
#encastre .encnav-choice-title{font:inherit;font-weight:650;font-size:clamp(15px,4vw,20px);color:#e1c59c;text-align:start;margin:0 0 10px}
#encastre .collections.encastre-blueprint-grid{margin-top:0}
#encastre .collections.encastre-blueprint-grid {gap:clamp(8px,2.4vw,16px)}
#encastre .collections.encastre-blueprint-grid > a.encastre-blueprint-card {min-height:clamp(81px,23vw,126px);grid-template-columns:clamp(32px,11vw,74px) minmax(0,1fr) 9px;padding:clamp(5px,1.8vw,15px);border-color:#806b51}
#encastre .encastre-blueprint-card .encastre-blueprint-copy strong {font-size:clamp(12px,3.8vw,21px)}
#encastre .encastre-blueprint-card .encastre-blueprint-copy bdi {font-size:clamp(9px,2.55vw,15px)}
#encastre a.velato-feature[href="/concealed-sets/"] {display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);align-items:stretch;min-height:clamp(86px,24vw,123px);margin-top:16px}
#encastre a.velato-feature[href="/concealed-sets/"] > span {display:block;align-self:center;text-align:start;padding:9px 13px;font-size:clamp(13px,3.75vw,20px);line-height:1.26}
#encastre a.velato-feature[href="/concealed-sets/"] bdi {font-size:clamp(10px,2.95vw,16px)}
#encastre a.velato-feature[href="/concealed-sets/"] small {margin-top:4px;font-size:clamp(9px,2.7vw,15px)}
#encastre a.velato-feature[href="/concealed-sets/"] .velato-strip {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));height:100%;min-height:0;gap:0;overflow:hidden}
#encastre a.velato-feature[href="/concealed-sets/"] .velato-strip img {display:block;width:100%;height:100%;max-height:clamp(86px,24vw,123px);object-fit:cover;min-height:0}

#concealed-sets .encnav-back{display:flex;align-items:center;justify-content:center;gap:8px;color:#dec49c;background:#211e18;border:1px solid #6c5a40;border-radius:12px;padding:11px 14px;margin:0 0 16px;text-decoration:none;font-weight:600;min-height:44px}
#concealed-sets .encnav-back:focus-visible,#encastre a:focus-visible{outline:2px solid #dec49c;outline-offset:3px}
"""


def diagram(kind):
    return '<svg class="encastre-blueprint-art" viewBox="0 0 100 90" aria-hidden="true" focusable="false">' + ART[kind] + '</svg>'


def add_style(html, css_path):
    if "</head>" in html:
        ix = html.index("</head>")
    else:
        ix = html.rfind("</style>", 0, html.index('<div class="app">'))
        if ix < 0:
            raise ValueError("Expected the implicit concealed collection head")
        ix += len("</style>")
    return html[:ix] + f'\n<link rel="stylesheet" href="{css_path}">\n' + html[ix:]


def install_encastre_blueprint(output):
    css = asset(output, "encastre-blueprint.css", CSS.encode("utf-8"))
    category = output / "encastre/index.html"
    html = category.read_text(encoding="utf-8")
    panel = re.compile(r'<section\b[^>]*\bid="encastre"[^>]*>.*?</section>', re.S)
    cat = re.compile(r'<a class="encastre-category-link" href="/([a-z-]+)/"><span class="encastre-category-name"><span lang="ar">([^<]+)</span>(<bdi[^>]*>[^<]+</bdi>)</span></a>')
    banner = re.compile(r'<a class="velato-feature" href="/floor-ceiling-wall-mixers/">.*?</a>', re.S)

    def category_panel(m):
        page = m[0]
        if [a[1] for a in cat.finditer(page)] != [slug for slug, _ in CATEGORY_ROUTES]:
            raise ValueError("Unexpected concealed category routes")
        for slug, _ in CATEGORY_ROUTES:
            if not (output / slug / "index.html").is_file():
                raise ValueError(f"Missing concealed category: {slug}")
        def card(a):
            slug, ar, en = a.groups()
            return (f'<a class="encastre-blueprint-card" href="/{slug}/">{diagram(dict(CATEGORY_ROUTES)[slug])}'
                    f'<span class="encastre-blueprint-copy"><strong>{ar}</strong>{en}</span>'
                    '<span class="encastre-blueprint-arrow" dir="ltr" aria-hidden="true">&#8249;</span></a>')
        page = page.replace('<div class="collections category-list">', '<div class="collections category-list encastre-blueprint-grid">', 1)
        if 'encastre-blueprint-grid' not in page:
            raise ValueError("Missing concealed category card grid")
        page = cat.sub(card, page)
        grid_pattern = re.compile(
            r'(<a class="velato-feature" href="/concealed-sets/">.*?</a>)\s*'
            r'(<div class="collections category-list encastre-blueprint-grid">.*?</div>)',
            re.S,
        )
        page, count = grid_pattern.subn(
            lambda parts: '<h2 class="encnav-choice-title">تصفّح حسب القطعة</h2>\n'
            + parts[2] + '\n' + parts[1],
            page,
        )
        if count != 1:
            raise ValueError("Expected complete sets immediately before the concealed categories")
        page, count = re.subn(
            r'<p class="catalog-intro">[^<]+</p>',
            '<p class="catalog-intro">اختَر خلاط دفن حسب القطعة، أو تصفّح الأطقم الكاملة للحمّام.</p>',
            page,
            count=1,
        )
        if count != 1:
            raise ValueError("Missing concealed category introduction")
        mount_cards = "".join(
            f'<a href="/{MOUNT_PAGE}/#mount-{mount}">{diagram(mount)}'
            f'<span><strong>{ar}</strong><bdi lang="en" dir="ltr">{en}</bdi><small>{details}</small></span></a>'
            for mount, ar, en, details in MOUNTS
        )
        block = ('<section class="encastre-mounts" aria-labelledby="encastre-mount-title">'
                 '<h2 id="encastre-mount-title">خلاطات حسب مكان التثبيت</h2>'
                 '<p>تصفّح الخلاطات حسب طريقة التأسيس في الحمام</p>'
                 f'<div class="encastre-mount-grid">{mount_cards}</div></section>')
        page, count = banner.subn(lambda _: block, page)
        if count != 1:
            raise ValueError("Expected one concealed mount banner")
        return page

    html, count = panel.subn(category_panel, html)
    if count != 1:
        raise ValueError("Expected one concealed page panel")
    category.write_text(add_style(html, css), encoding="utf-8")

    sets_page = output / "concealed-sets/index.html"
    sets_html = sets_page.read_text(encoding="utf-8")
    sets_grid = re.compile(
        r'(<section\b[^>]*\bid="concealed-sets"[^>]*><header\b.*?</header>)(\s*<div class="cabinet-gallery">)',
        re.S,
    )
    other_categories = ('<a class="encnav-back" href="/encastre/">'
                        'تصفّح باقي أقسام الدفن <span aria-hidden="true">‹</span></a>')
    sets_html, count = sets_grid.subn(lambda m: m[1] + other_categories + m[2], sets_html)
    if count != 1:
        raise ValueError("Expected one concealed sets product grid")
    sets_page.write_text(add_style(sets_html, css), encoding="utf-8")

    catalog = output / MOUNT_PAGE / "index.html"
    html = catalog.read_text(encoding="utf-8")
    panel = re.compile(r'<section\b[^>]*\bid="' + MOUNT_PAGE + r'"[^>]*>.*?</section>', re.S)
    def mount_catalog(m):
        part = m[0]
        grid = '<div class="cabinet-gallery">'
        if part.count(grid) != 1:
            raise ValueError("Expected one mounting catalog grid")
        observed = re.findall(r'<a class="hero mixer-product" href="/([a-z0-9-]+)/">', part)
        if observed != [slug for slug, _ in MOUNT_PRODUCTS]:
            raise ValueError("Review change to mounting catalog and classify all cards")
        part = part.replace(grid, f'<a class="encastre-mount-reset" href="/{MOUNT_PAGE}/">عرض كل طرق التثبيت</a>' + grid, 1)
        anchored = set()
        for slug, kind in MOUNT_PRODUCTS:
            control = f'<a class="hero mixer-product" href="/{slug}/">'
            target = f' id="mount-{kind}"' if kind not in anchored else ""
            part = part.replace(control, control[:-1] + f' data-mount="{kind}"{target}>', 1)
            anchored.add(kind)
        return part
    html, count = panel.subn(mount_catalog, html)
    if count != 1:
        raise ValueError("Expected one mounting catalog panel")
    catalog.write_text(add_style(html, css), encoding="utf-8")
