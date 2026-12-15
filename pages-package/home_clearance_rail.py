"""Show a swipeable, in-catalog clearance selection at the end of Collections."""

from html import escape
import json
from pathlib import Path
import re

from home_showcase import asset

FEATURED = (
    ("clearance-antique-bath-bronze", "BRONZE", "خلاط بانيو أنتيك", "برونزي"),
    ("clearance-aqua-basin-rose-gold", "ROSE GOLD", "خلاط مغسلة أكوا", "روز غولد"),
    ("clearance-kitchen-spring-black", "BLACK", "خلاط مجلى راصور", "أسود"),
    ("clearance-senator-basin-bronze", "BRONZE", "خلاط مغسلة سيناتور", "برونز"),
)
CARD_ANCHOR = re.compile(r'<a\b[^>]*\bid="clearance-preview"[^>]*>.*?</a>', re.S)
IMAGE_PATH = re.compile(r"/assets/[a-zA-Z0-9._/-]+\.(?:webp|jpg|jpeg|png)", re.I)
STYLE = """\
#collections .clr-home{grid-column:1/-1;padding:0;margin:13px 0 5px;min-width:0;scroll-margin-top:106px}
.clr-head{display:flex;align-items:center;justify-content:space-between;gap:7px;margin:0 0 13px}
.clr-heading{display:flex;align-items:center;gap:7px;min-width:0;flex-wrap:wrap}
.clr-head h2{color:#f4e5d2;font-size:clamp(15px,4.2vw,22px);line-height:1.35;margin:0;white-space:nowrap;letter-spacing:0}
.clr-limited{border:1px solid #6b5139;border-radius:20px;padding:3px 6px;color:#dab38d;font-size:9px;white-space:nowrap;background:#251c15}
.clr-show-all{color:#d7ad87;font-size:clamp(10px,2.95vw,13px);white-space:nowrap;text-decoration:none;padding:6px 1px}
.clr-show-all span{margin-inline-start:3px}
.clr-rail{display:grid;grid-auto-flow:column;grid-auto-columns:30.3%;gap:8px;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;overscroll-behavior-inline:contain;scrollbar-width:none;padding-bottom:2px}
.clr-rail::-webkit-scrollbar{display:none}
.clr-card{isolation:isolate;scroll-snap-align:start;display:flex;flex-direction:column;align-items:center;min-width:0;min-height:188px;text-align:center;padding:5px 5px 10px;border:1px solid #534333;border-radius:12px;background:linear-gradient(145deg,#241e17,#1a1712);color:#f5e6d6;text-decoration:none}
.clr-card figure{width:100%;height:123px;display:grid;place-items:center;margin:0 0 5px;overflow:hidden}
.clr-card img{height:100%;width:100%;object-fit:contain;object-position:center;mix-blend-mode:screen;display:block}
.clr-name{font-weight:650;font-size:clamp(9.5px,2.7vw,12px);line-height:1.45;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}
.clr-finish{font-size:9px;color:#bda58e;margin-top:1px;line-height:1.55}
.clr-card bdi{margin-top:auto;color:#e5b887;font-size:15px;font-weight:720;line-height:1.3}
.clr-card:focus-visible,.clr-rail:focus-visible,.clr-show-all:focus-visible{outline:2px solid #e4b889;outline-offset:-2px}
@media(min-width:650px){.clr-rail{grid-auto-columns:23.6%;gap:12px}.clr-card figure{height:152px}.clr-card{min-height:217px}}
/* Restore the old rail styles inside the Collections category grid. */
#collections .clr-home a::after {content:none}
#collections .clr-home .clr-show-all {
  all:unset; display:inline-flex; align-items:center; gap:3px; white-space:nowrap; cursor:pointer;
  color:#d7ad87; font-size:clamp(10px,2.95vw,13px); padding:6px 1px;
}
#collections .clr-home .clr-show-all:focus-visible {outline:2px solid #e4b889; outline-offset:2px}
#collections .clr-home .clr-rail .clr-card {
  display:flex; flex-direction:column; align-items:center; gap:0; justify-content:initial;
  min-height:188px; text-align:center; padding:5px 5px 10px;
  border:1px solid #534333; border-radius:12px; background:linear-gradient(145deg,#241e17,#1a1712); color:#f5e6d6;
}
#collections .clr-home .clr-rail .clr-card .clr-finish {align-self:center; font-size:9px}
#collections .clr-home .clr-rail .clr-card bdi {align-self:center; margin-top:auto}
@media(min-width:650px){#collections .clr-home .clr-rail .clr-card{min-height:217px}}

"""


def install_collections_clearance_rail(output):
    page = output / "collections" / "index.html"
    raw = page.read_text(encoding="utf-8")
    if len(CARD_ANCHOR.findall(raw)) != 1:
        raise ValueError("Missing or repeated existing Collections clearance card")
    catalog = json.loads((output / "invitation-price-catalog.json").read_text(encoding="utf-8"))
    cards = []
    for sku, variant, title, finish in FEATURED:
        product = catalog["catalog"].get(sku, {})
        stock = catalog["stock"]
        denied = stock.get(sku, [])
        if sku in stock and (not isinstance(denied, list) or variant in denied):
            continue
        price = product.get("prices", {}).get(variant)
        image = product.get("images", {}).get(variant, "")
        if product.get("final") is not True or not isinstance(price, (int, float)) or not 0 < price < 100000:
            continue
        if not IMAGE_PATH.fullmatch(image) or ".." in image or not (output / image.lstrip("/")).is_file():
            continue
        if not (output / sku / "index.html").is_file():
            continue
        cards.append(f'''<a href="/{sku}/" class="clr-card"><figure><img src="{image}" width="790" height="988" loading="lazy" decoding="async" alt=""></figure>
  <span class="clr-name">{escape(title)}</span><span class="clr-finish">{escape(finish)}</span><bdi dir="ltr">${price:.2f}</bdi></a>''')
    if len(cards) < 2:
        # Keep the existing working clearance entry when there aren't enough cards to swipe.
        return 0
    rail = '''<section id="clearance-preview" class="clr-home" dir="rtl" aria-labelledby="clr-title">
<div class="clr-head"><div class="clr-heading"><h2 id="clr-title">تصفية مختارات <bdi dir="ltr">SAAD</bdi></h2><span class="clr-limited">كميات محدودة</span></div><a class="clr-show-all" href="/clearance/">عرض الكل <span aria-hidden="true">←</span></a></div>
<div class="clr-rail" role="region" aria-label="مختارات التصفية" tabindex="0">''' + "".join(cards) + '''</div></section>'''
    style = asset(output, "clearance-collections-rail.css", STYLE.encode("utf-8"))
    raw = CARD_ANCHOR.sub(lambda _: rail, raw, count=1)
    script = asset(output, "collections-clearance-rail.js", Path(__file__).with_name("collections_clearance_rail.js").read_bytes())
    raw = raw.replace("</head>", f'<link rel="stylesheet" href="{style}">\n<script defer src="{script}"></script>\n</head>', 1)
    page.write_text(raw, encoding="utf-8")
    return len(cards)
