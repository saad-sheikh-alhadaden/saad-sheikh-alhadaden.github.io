"""Install the approved blueprint cards only at the two bathroom category entry routes."""
import re
from html import escape
from home_showcase import asset

ARROW = ('<span class="bath-choice-arrow" aria-hidden="true"><svg viewBox="0 0 16 16" '
         'fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
         '<path d="m9.5 3.5-4 4.5 4 4.5"/></svg></span>')
DRAWINGS = {
    "floor": """
<g class="guide"><path d="M37 24h113v91H37zM88 8v154M10 92h168M26 31h57m-47-10v130m125-62v61m-18-56h34m-36 56h34M119 150h32M40 11v17m51-17v17M39 18h53m-54 4 6-7m43 7 6-7M29 34l9 7m-9 101 9 7m118-52 8 6m-8 43 8 7"/></g>
<path class="ground" d="M16 150l44-8 61 19 46-14m-70 3 65-19"/>
<path class="body" d="M43 32q14-5 47-3l11 1q7 1 7 6l-2 49-18 17-44-11q-3-3-3-12V38q0-4 2-6Z"/>
<path d="M42 35q2 6 22 5l43-4M52 43l1 39m3-39 1 42m16-52 17-1"/>
<path class="body" d="M41 83q7 9 27 3l44-12 30 9q21 6 23 14 2 4-1 11l-13 37q-3 10-17 11-27 4-50-6l-28-10-5-27q-4-10-10-23Z"/>
<path d="M65 85q4 13 45 19 32 6 55-4M66 90q14 15 67 19 21 1 31-4M56 100q27 3 35 44m-27-43 4 41m31 3 .1.1M71 84l41-10 30 9q22 6 21 14-7 11-51 5-28-4-41-12-5-4 0-6Z"/>
""",
    "wall": """
<g class="guide"><path d="M90 13v143M13 86h159m-15-35v89M48 78h103M142 87h30m-26 47h26m-3-47v47M25 81v44m-8-44h29m-28 44h30M24 79l6 6m-6 38 6 6m136-44 6 6m-6 41 6 6M103 54h37m-5-4v8"/></g>
<path class="ground" d="M42 18v139m-24 0h150M38 85l52-10M42 25l-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 1-5 8m5 6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6m13-6-5 6"/>
<path class="body" d="M43 85q0-5 12-6l42-12 34 8q18 5 18 11 0 13-9 30-7 14-17 17-19 6-45 0l-24-7q-8-6-10-31Z"/>
<path d="M44 86q26 12 57 13 36 2 48-10M49 85q12 10 54 11 35 0 45-9M55 80q1-3 10-5l32-8 34 8q15 4 16 9-5 9-46 10-32-3-45-10-4-2-1-4Zm-5 15 11 4 3 11-10-3-4-12Zm26 37q9 7 17 7t11-5M137 101q-2 16-14 27"/>
""",
    "fittings": """
<g class="guide"><path d="M16 46h70m-60-8v113m59-109v43M17 128h54m-49-83 8 6m-8 74 8 6M94 9v74m-4 63h112m2-40v36m-65-43 73-25m-139 64 79-43m-70 60 112-60m-79 66 98-57m-20-19 29 18"/></g>
<path class="ground" d="M0 39l144-26m0-14v86l85 20m-85-20L27 152m202-17L90 174"/>
<path class="body" d="M52 44q1-9 12-11l16-1q8 0 8 9t-6 10l-18 1-3 19-9 12-10-3 8-20Z"/>
<path d="M53 46q10 3 18 1m-20 1-4 12m-5 19 12 3m10-47 15-1m1 1q5 7 2 15m3-13 0 10M57 53l-5 12m-8 16-3 24m9-23-3 25"/>
<circle class="body" cx="47" cy="111" r="13"/><circle cx="47" cy="111" r="8"/>
<path class="body" d="M48 105h22v11H56v8h-9v-10Z"/>
<path d="M65 107v7m-18 10q5 25-2 47m8-47q5 25-2 47m53-171v20q1 23 11 24t12-32V0m-20 0v19q1 20 8 20t9-29V0"/>
<path class="body" d="m91 149 93-53 20 5-94 57Z"/><path d="m97 148 87-49 14 3-88 53Z" />
<path d="m109 150 80-47m-74 49 79-47m-78 39 5 2m4-8 5 2m4-8 5 2m4-8 5 2m4-8 5 2m4-8 5 2m4-8 5 2m4-8 5 2"/>
""",
    "decor": """
<g class="guide"><path d="M34 34h161m-165 3v32m168-33v28M21 51h185M45 122h151m-145-27v56m144-51v49M82 84v71m74-77v79m-124-5h167"/></g>
<circle class="body" cx="44" cy="52" r="7"/><circle class="body" cx="185" cy="52" r="7"/>
<path class="body" d="M44 50h141v4H44q-3-2 0-4z"/>
<path class="body" d="M50 55h68l-3 42-8-4-7 4-7-4-8 4-8-4-7 4-8-4-8 4z"/>
<path class="mirror-detail" d="M63 61v25m12-25v25m14-25v25m16-25v25"/>
<path class="body" d="M56 116q0-5 5-5h20q5 0 5 5v27q0 5-5 5H61q-5 0-5-5Z"/>
<path d="M65 111v-7h11v7m-6-7v-8h14m-14 34 8-7"/>
<path class="body" d="M109 118h31l-4 28q-12 6-23 0z"/>
<path d="M109 118q14 6 31 0m-16-2-2-20m9 20 4-22m-14 3-2-7m16 3 2-6"/>
<path class="body" d="M155 140q-2-13 12-15 7-4 20 2l9 8q2 5-5 5z"/>
<path d="M155 140h41l-4 6h-33z"/>
""",
    "mirrors": """
<g class="guide"><path d="M17 15h83m-79 2v129m-6 0h86M58 6v151M9 85h216m-106-44h93m-91-5v99m89-97v98m-93-3h104m-92 10h69"/></g>
<rect class="mirror-halo" x="30" y="12" width="79" height="141" rx="39.5"/>
<rect class="mirror-shine" x="32" y="14" width="75" height="137" rx="37.5"/>
<rect class="mirror-face" x="36" y="18" width="67" height="129" rx="33.5"/>
<path class="mirror-detail" d="M49 58l30-26m-21 27 12-10m4 73 18-21m-15 19 14-7M39 90l49-54"/>
<circle cx="66" cy="129" r="1.8"/><circle cx="73" cy="129" r="1.8"/>
<rect class="mirror-halo" x="119" y="53" width="98" height="73" rx="9"/>
<rect class="mirror-shine" x="121" y="55" width="94" height="69" rx="8"/>
<rect class="mirror-face" x="125" y="59" width="86" height="61" rx="6"/>
<path class="mirror-detail" d="m134 86 23-19m-14 21 12-10m18 28 29-25m-19 25 12-10"/>
<circle cx="200" cy="111" r="1.8"/>
""",
}

CARDS = {
    "toilets": (
        ("stand-toilets", "تواليتات أرضية", "Floor-Standing Toilets", "تركيب مباشر على الأرضية", "floor"),
        ("wall-toilets", "تواليتات معلّقة", "Wall-Hung Toilets", "تثبيت جداري (الكرسي فقط)", "wall"),
    ),
    "accessories": (
        ("bathroom-fittings", "إكسسوارات تأسيس الحمام", "Water & Shower Fittings", "شطافات، مصارف مياه، وإكسسوارات الدوش", "fittings"),
        ("bathroom-accessories", "إكسسوارات الديكور", "Bath Accessories", "حوامل مناشف، موزّعات صابون وأطقم إكسسوار", "decor"),
        ("bathroom-mirrors", "مرايا الحمام", "Bathroom Mirrors", "مرايا مضيئة بأشكال ومقاسات مختلفة", "mirrors"),
    ),
}
CSS = """
#toilets .bath-choice-deck, #accessories .bath-choice-deck {display:grid;gap:10px;margin-block:clamp(16px,5vw,36px) 14px}
#toilets .bath-choice-deck {grid-template-columns:repeat(2,minmax(0,1fr))}
#accessories .bath-choice-deck {grid-template-columns:minmax(0,1fr)}
.bath-choice-deck .bath-choice-card {
 box-sizing:border-box;display:grid;min-width:0;align-items:stretch;overflow:hidden;
 border:1px solid #6f5a3f;border-radius:clamp(11px,3vw,18px);
 background:linear-gradient(137deg,#191714,#211c17);color:#f7ecde;text-decoration:none;
}
.bath-choice-deck .bath-choice-card:focus-visible {outline:2px solid #e5bf88;outline-offset:3px}
#toilets .bath-choice-card {grid-template-rows:auto 1fr}
#accessories .bath-choice-card {grid-template-columns:55% 45%}
.bath-choice-illustration {display:grid;place-items:center;min-width:0;min-height:0;
 background:radial-gradient(ellipse at 50% 65%,#33271935,transparent 68%),#191713}
#toilets .bath-choice-illustration {aspect-ratio:1.04;border-block-end:1px solid #5b4935;padding:6%}
#accessories .bath-choice-illustration {border-inline-start:1px solid #5b4935}
.bath-choice-art {width:100%;height:auto;max-height:100%;display:block;color:#b9925b;stroke:currentColor;fill:none;stroke-width:.93;stroke-linecap:round;stroke-linejoin:round}
.bath-choice-art .body {fill:#1e1a15;stroke:#bf9b65;stroke-width:1.15}
.bath-choice-art .guide {stroke:#8c7253;opacity:.65;stroke-dasharray:1.3 2.4;stroke-width:.64}
.bath-choice-art .ground {stroke:#796046;stroke-width:.7}
.bath-choice-art .mirror-face {fill:#25211a;stroke:#c09660;stroke-width:.85}
.bath-choice-art .mirror-shine {stroke:#e6c58e;stroke-width:2}
.bath-choice-art .mirror-halo {stroke:#c79758;stroke-width:5;opacity:.24}
.bath-choice-art .mirror-detail {stroke:#675740;stroke-width:.76}
.bath-choice-deck .bath-choice-copy {
 min-width:0;box-sizing:border-box;display:flex;flex-direction:column;align-items:flex-start;
 justify-content:center;text-align:start;padding:clamp(9px,3.2vw,24px);gap:4px;
}
#accessories .bath-choice-copy {min-height:clamp(110px,31vw,210px);padding-inline:clamp(8px,2.9vw,22px)}
.bath-choice-copy strong {font-size:clamp(11px,3vw,20px);line-height:1.25;color:#faf0e2}
#accessories .bath-choice-copy strong {font-size:clamp(12px,3.45vw,22px)}
.bath-choice-copy bdi {font-size:clamp(9px,2.66vw,16px);line-height:1.24;color:#cfad7d;text-align:right}
.bath-choice-copy small {font-size:clamp(8px,2.5vw,13px);line-height:1.33;color:#c5b298}
.bath-choice-arrow {display:grid;width:clamp(19px,5.2vw,29px);aspect-ratio:1;place-items:center;
 border-radius:50%;margin-block-start:5px;color:#edc894;background:#85664147}
#accessories .bath-choice-arrow {background:#d6ad74;color:#382819}
.bath-choice-arrow svg {display:block;width:53%;height:auto}
@media(min-width:721px){
 #toilets .bath-choice-deck,#accessories .bath-choice-deck{max-width:780px}
 #accessories .bath-choice-illustration{max-height:230px}
}
"""


def install_bathroom_choice_cards(output):
    stylesheet = asset(output, "bathroom-choice-cards.css", CSS.encode("utf-8"))
    for route, cards in CARDS.items():
        page = output / route / "index.html"
        html = page.read_text(encoding="utf-8")
        panel = re.compile(r'<section\b[^>]*\bid="' + route + r'"[^>]*>.*?</section>', re.S)
        def replace(m):
            doc = m[0]
            prev = re.search(r'<div class="toilet-choices">(?:\s*<a\b[^>]*>.*?</a>\s*){' + str(len(cards)) + r'}</div>', doc, re.S)
            if not prev or re.findall(r'\bhref="/([a-z-]+)/"', prev[0]) != [c[0] for c in cards]:
                raise ValueError(f"Unexpected {route} choice links")
            viewbox = "0 0 180 170" if route == "toilets" else "0 0 230 170"
            deck = []
            for slug, ar, en, description, art in cards:
                if not (output / slug / "index.html").is_file():
                    raise ValueError(f"Missing bathroom choice destination: {slug}")
                drawing = f'<svg class="bath-choice-art" viewBox="{viewbox}" aria-hidden="true" focusable="false">{DRAWINGS[art]}</svg>'
                copy = (f'<span class="bath-choice-copy"><strong>{ar}</strong>'
                        f'<bdi lang="en" dir="ltr">{escape(en)}</bdi><small>{description}</small>{ARROW}</span>')
                picture = f'<span class="bath-choice-illustration">{drawing}</span>'
                deck.append(f'<a href="/{slug}/" class="bath-choice-card">' +
                            (picture + copy if route == "toilets" else copy + picture) + '</a>')
            return doc[:prev.start()] + '<div class="bath-choice-deck">' + "".join(deck) + '</div>' + doc[prev.end():]
        html, count = panel.subn(replace, html)
        if count != 1:
            raise ValueError(f"Expected a single {route} panel")
        if "</head>" in html:
            ix = html.index("</head>")
        else:
            ix = html.rfind("</style>", 0, html.index('<div class="app">'))
            if ix < 0:
                raise ValueError(f"Expected the implicit {route} document head")
            ix += len("</style>")
        html = html[:ix] + f'\n<link rel="stylesheet" href="{stylesheet}">\n' + html[ix:]
        page.write_text(html, encoding="utf-8")
