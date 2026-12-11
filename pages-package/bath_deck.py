"""Install the four approved bathroom category cards on Home and Collections."""
from pathlib import Path
import json
import re

from collections_page import GRID, HOME_GRID
from home_showcase import asset

SOURCE = Path(__file__).with_name("bath-deck")
BASE = "https://saad1910.com"
ANCHOR = re.compile(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>.*?</a>', re.S)
DIVIDER = '<hr class="collection-divider" aria-hidden="true">'
LD = re.compile(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)
LEFT = "M.043 0H.788Q.811 0 .817 .05L.992 .947Q1 1 .973 1H.043Q0 1 0 .91V.09Q0 0 .043 0Z"
RIGHT = "M.027 0H.957Q1 0 1 .09V.91Q1 1 .957 1H.214Q.193 1 .184 .95L.008 .055Q0 0 .027 0Z"
SHOWER = (
    '<svg class="bath-deck-icon bath-deck-icon--shower" viewBox="0 0 104 104" aria-hidden="true" focusable="false" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M10 19 36 9c22 0 49 1 61 7v65C80 94 42 100 10 86Z" fill="#22231e" stroke="#d7a977" stroke-width="1.8"/>'
    '<path d="M10 19c26 9 63 7 87-3M59 24v68M13 90c24 14 67 11 85-3M13 83c27 11 61 8 81-4" stroke="#bb9168" stroke-width="1.3"/>'
    '<path d="M36 9v20M65 49v11m-12-9v11M77 37l11-8m-11 13 14-10" stroke="#dfb489" stroke-width="1.5"/>'
    '<path d="M28 66V35l6-4h11v4m-7 2 11-1" stroke="#e9c39a" stroke-width="1.65"/>'
    '<path d="m38 42-2 10m5-10-2 11m6-11-2 10m5-11-2 10" stroke="#82a9a0" stroke-width=".95"/></svg>'
)
TUB = (
    '<svg class="bath-deck-icon bath-deck-icon--tub" viewBox="0 0 120 86" aria-hidden="true" focusable="false" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M8 40c12-14 27-16 50-8 22 8 44 0 55 8-7 17-11 29-29 30H35C20 69 14 56 8 40Z" fill="#29221b" stroke="#d7a977" stroke-width="1.8"/>'
    '<path d="M8 40c17 12 74 11 105 0" stroke="#efc799" stroke-width="1.6"/>'
    '<path d="M22 40c13-6 22 4 41 1 15-3 27 1 37-3" stroke="#a6815e" stroke-width="1.2"/>'
    '<path d="M30 74q30 6 65 0" stroke="#604a38" stroke-width="1.1"/>'
    '<g stroke="#ddb483" stroke-width="1.05"><circle cx="40" cy="19" r="1.8"/><circle cx="54" cy="14" r="3.1"/><circle cx="67" cy="22" r="1.8"/><circle cx="80" cy="17" r="1.7"/></g></svg>'
)
ARROW = ('<svg class="bath-deck-arrow" aria-hidden="true" focusable="false" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.35">'
         '<path d="M16 10H4m5-5-5 5 5 5" stroke-linecap="round" stroke-linejoin="round"/></svg>')

COLLECTIONS_ICONS = {
    "/washbasins/": '<path d="M3 25h34v10H3zM6 35v3m28-3v3M20 25v10m-4-5h1m6 0h1M5 18h30c-2 5-6 7-15 7s-13-2-15-7zm15 0V9a3 3 0 0 1 6 0v3h-3M11 18v-3m18 3v-3"/>',
    "/toilets/": '<path d="M26 18V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v17c0 5-4 9-7 11v4H14v-5c-5-3-9-6-10-10h22m1-15h8M3 18h23v4H3z"/>',
    "/smart-showers/": '<path d="M21 12V8a6 6 0 0 1 6-6h10m-16 9V8a3 3 0 0 1 3-3h13M5 21h29c-2-7-8-10-14-10S8 14 5 21zm0 0v3h29v-3M10 28l-1 3m0 3-1 3m9-9-.5 3m0 3-.5 3m9-9 .5 3m0 3 .5 3m8-9 1 3m0 3 1 3"/>',
    "/jacuzzis-bathtubs/": '<path d="M2 23c6-6 12-6 18-3 7 3 14 0 18 3-3 7-7 10-13 10H14C8 33 4 29 2 23zm0 0c7 4 25 4 36 0m-24 13h12"/><circle cx="13" cy="12" r="1"/><circle cx="20" cy="9" r="2"/><circle cx="28" cy="14" r="1.25"/>',
    "/accessories/": '<path d="M3 6h21M3 23h21m-19 0v4h14l4-4V8H5zM10 8v15m15 13h13v-3H25zm7-3v-8a3 3 0 0 1 3-3h1a3 3 0 0 1 3 3v8m-4-11v-4h4m-23 18h7"/>',
}
COLLECTIONS_BATH_CSS = """
#collections .collection-groups > a.bath-deck-category {
 position:relative;display:grid;grid-template-columns:clamp(23px,9vw,40px) minmax(0,1fr) 12px;
 align-items:center;justify-items:stretch;gap:clamp(3px,1.4vw,9px);padding:10px clamp(6px,2.1vw,14px);
 min-height:75px;border:1px solid #62513e;border-radius:12px;
 background:radial-gradient(ellipse at 86% 0%,#57432c45,transparent 74%),#211c17;
 text-align:right;
}
#collections .collection-groups > a.bath-deck-category--wide {
 grid-column:1/-1;min-height:75px;padding-inline:14px;gap:12px;
}
#collections .collection-groups > a.bath-deck-category::after {content:none}
#collections .bath-deck-category-icon {width:100%;height:auto;color:#d4a778}
#collections .bath-deck-category-copy {min-width:0}
#collections .bath-deck-category-copy strong {
 display:block;color:#f8eedf;line-height:1.28;font-size:clamp(10px,3.55vw,16px);
}
#collections .bath-deck-category-copy small {
 display:block;color:#c9a887;line-height:1.25;margin-top:3px;font-size:clamp(9px,2.9vw,13px);
}
#collections .bath-deck-category > .bath-deck-arrow {
 position:static;transform:none;width:12px;height:12px;color:#cfa979;
}
#collections .collection-groups > a.bath-deck-category--tub {
 grid-template-columns:clamp(23px,7.7vw,36px) minmax(0,1fr);
}
#collections .bath-deck-category--tub strong {font-size:clamp(10px,2.9vw,15px)}
#collections .bath-deck-category--tub small {font-size:clamp(9px,2.55vw,12px)}
#collections .bath-deck-category:focus-visible {outline:2px solid #efcfa5;outline-offset:3px}
#collections .collection-groups > a.collection-kitchen-card {position:relative}
#collections .collection-groups > a.collection-kitchen-card::after {
 content:"←";position:absolute;left:8px;bottom:8px;color:#cfa979;font-size:13px;pointer-events:none;
}
"""


def category_card(href, ar, en, kind=""):
    icon = (f'<svg class="bath-deck-category-icon" viewBox="0 0 40 40" aria-hidden="true" focusable="false" '
            f'fill="none" stroke="currentColor" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round">'
            f'{COLLECTIONS_ICONS[href]}</svg>')
    css_class = "bath-deck-category" + (" bath-deck-category--" + kind if kind else "")
    return (f'<a class="{css_class}" href="{href}" dir="rtl">{icon}'
            f'<span class="bath-deck-category-copy"><strong>{ar}</strong>'
            f'<small><bdi lang="en" dir="ltr">{en}</bdi></small></span>'
            f'{"" if kind == "tub" else ARROW}</a>')


def pair_card(side, href, ar, en, outline):
    svg = ('<svg class="bath-deck-outline" aria-hidden="true" focusable="false" width="100%" height="100%" '
           f'viewBox="0 0 1 1" preserveAspectRatio="none"><path d="{outline}" vector-effect="non-scaling-stroke"/></svg>')
    return (f'<a class="bath-deck-pair-link bath-deck-pair-link--{side}" href="{href}">{svg}'
            f'<span class="bath-deck-pair-copy" dir="rtl"><strong>{ar}</strong>'
            f'<small lang="en" dir="ltr">{en}</small></span></a>')


def install_bath_deck(output):
    art = asset(output, "bath-deck-antique-bronze.webp", (SOURCE / "antique-bronze.webp").read_bytes())
    css = asset(output, "bath-deck.css", (SOURCE / "cards.css").read_bytes())
    basalt = pair_card("right", "/washbasins/", "المغاسل والكبائن", "Basins &amp; Vanities", RIGHT)
    shower = pair_card("left", "/smart-showers/", "الشاورات الذكية", "Smart Shower", LEFT)
    clip = ('<svg class="bath-deck-clip" width="0" height="0" aria-hidden="true" focusable="false"><defs>'
            f'<clipPath id="bath-deck-left" clipPathUnits="objectBoundingBox"><path d="{LEFT}"/></clipPath>'
            f'<clipPath id="bath-deck-right" clipPathUnits="objectBoundingBox"><path d="{RIGHT}"/></clipPath>'
            '</defs></svg>')
    pair = f'<nav class="bath-deck-pair" aria-label="المغاسل والكبائن والشاورات الذكية">{clip}{basalt}{shower}</nav>'
    antique = (f'<a class="bath-deck-antique" href="/antique-collection/">'
               f'<img src="{art}" alt="" width="638" height="212" loading="lazy" decoding="async">'
               f'{ARROW}<span class="bath-deck-antique-copy" dir="rtl"><strong>آنتيك</strong>'
               '<small lang="en" dir="ltr">ANTIQUE</small></span></a>')
    bath = (f'<a class="bath-deck-jacuzzi" href="/jacuzzis-bathtubs/">{TUB}'
            '<span class="bath-deck-jacuzzi-copy" dir="rtl"><strong>جاكوزي وأحواض حمام</strong>'
            '<small lang="en" dir="ltr">Jacuzzis &amp; Bathtubs</small></span>'
            f'{SHOWER}</a>')

    def index_schema(match):
        data = json.loads(match[2])
        if not isinstance(data, dict) or data.get("@type") != "CollectionPage":
            return match[0]
        listing = data.get("mainEntity", {})
        items = listing.get("itemListElement", [])
        paths = {i.get("url") for i in items}
        if not {BASE+"/antique-collection/", BASE+"/smart-showers/"}.issubset(paths):
            return match[0]
        deck = ("/washbasins/", "/toilets/", "/smart-showers/", "/jacuzzis-bathtubs/",
                "/antique-collection/", "/accessories/")
        by_url = {i["url"]: i for i in items}
        indices = [j for j, i in enumerate(items) if i["url"] in {BASE+p for p in deck}]
        if len(indices) != len(deck):
            raise ValueError("Unexpected Collections schema deck")
        for j, path in zip(indices, deck):
            items[j] = by_url[BASE + path]
        for j, i in enumerate(items, 1):
            i["position"] = j
        return match[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + match[3]

    for path, pattern, is_home in (
        (output / "index.html", HOME_GRID, True),
        (output / "collections/index.html", GRID, False),
    ):
        def replace(m):
            body = m[2]
            links = {a[1]: a for a in ANCHOR.finditer(body)}
            expected = ("/encastre/", "/washbasins/", "/smart-showers/", "/toilets/", "/accessories/", "/jacuzzis-bathtubs/")
            if not all(path in links for path in expected):
                raise ValueError(f"Unexpected bathroom category links on {path}")
            between = body[links["/encastre/"].end():links["/washbasins/"].start()]
            if is_home:
                if between.strip() != DIVIDER:
                    raise ValueError("Unexpected Home bathroom divider")
            elif between.strip() != links["/antique-collection/"][0]:
                raise ValueError("Unexpected Collections Antique card")
            if body[links["/washbasins/"].end():links["/smart-showers/"].start()].strip():
                raise ValueError("Bath card pair is not adjacent")
            start = m.start(2) - m.start(0)
            end = m.end(2) - m.start(0)
            if is_home:
                body = (body[:links["/encastre/"].end()] + "\n" + pair + "\n" + antique +
                        body[links["/smart-showers/"].end():links["/jacuzzis-bathtubs/"].start()] +
                        bath + body[links["/jacuzzis-bathtubs/"].end():])
            else:
                deck = (
                    category_card("/washbasins/", "المغاسل والكبائن", "Basins &amp; Vanities"),
                    category_card("/toilets/", "كراسي تواليت", "Toilets"),
                    category_card("/smart-showers/", "الشاورات الذكية", "Smart Shower"),
                    category_card("/jacuzzis-bathtubs/", "جاكوزي وأحواض حمام", "Jacuzzis &amp; Bathtubs", "tub"),
                    antique,
                    category_card("/accessories/", "إكسسوارات الحمام", "Bathroom Accessories", "wide"),
                )
                body = (body[:links["/encastre/"].end()] + "\n" + "\n".join(deck) +
                        body[links["/jacuzzis-bathtubs/"].end():])
            return m[0][:start] + body + m[0][end:]
        doc, count = pattern.subn(replace, path.read_text(encoding="utf-8"), count=1)
        if count != 1:
            raise ValueError(f"Cannot locate exactly one collection group on {path}")
        if not is_home:
            doc = LD.sub(index_schema, doc)
        extra_style = "" if is_home else f"<style>{COLLECTIONS_BATH_CSS}</style>\n"
        path.write_text(doc.replace("</head>", f'<link rel="stylesheet" href="{css}">\n{extra_style}</head>', 1), encoding="utf-8")
