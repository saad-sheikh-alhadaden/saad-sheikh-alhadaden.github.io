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
        entry = next(i for i in items if i["url"] == BASE+"/antique-collection/")
        items.remove(entry)
        index = next(j for j, i in enumerate(items) if i["url"] == BASE+"/smart-showers/")
        items.insert(index+1, entry)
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
            body = (body[:links["/encastre/"].end()] + "\n" + pair + "\n" + antique +
                    body[links["/smart-showers/"].end():links["/jacuzzis-bathtubs/"].start()] +
                    bath + body[links["/jacuzzis-bathtubs/"].end():])
            return m[0][:start] + body + m[0][end:]
        doc, count = pattern.subn(replace, path.read_text(encoding="utf-8"), count=1)
        if count != 1:
            raise ValueError(f"Cannot locate exactly one collection group on {path}")
        if not is_home:
            doc = LD.sub(index_schema, doc)
        path.write_text(doc.replace("</head>", f'<link rel="stylesheet" href="{css}">\n</head>', 1), encoding="utf-8")
