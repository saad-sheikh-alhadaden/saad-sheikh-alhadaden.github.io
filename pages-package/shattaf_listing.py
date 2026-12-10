"""Cross-list a single shattaf SKU and show color-matched alternatives to Milano."""
from html import escape
import json
import re
from urllib.parse import urlsplit

from goccia_products import BASE, dump, get_panel, replace_once
from home_showcase import asset
from stock_availability import OUT_OF_STOCK

SLUG = "shattaf-mixer"
ROUTE = f"/{SLUG}/"
TITLE = "خلاط شطّاف"
CSS = """
#bathroom-fittings .shattaf-spotlight{
 display:grid;grid-template-columns: minmax(0,1.08fr) minmax(0,1fr);
 align-items:stretch;min-height:170px;margin:0 auto 12px;width:100%;max-width:1020px;
 overflow:hidden;border:1px solid #6d5941;border-radius:16px;text-decoration:none;
 color:#f8eddb;background:linear-gradient(145deg,#2c261f,#191613 70%);text-align:start;
}
#bathroom-fittings .shattaf-spotlight-media{position:relative;min-width:0;background:#e6e1de;overflow:hidden}
#bathroom-fittings .shattaf-spotlight-media img{width:100%;height:100%;display:block;position:absolute;inset:0;object-fit:cover;object-position:center top}
#bathroom-fittings .shattaf-spotlight .mixer-product-copy{
 min-width:0;display:grid;align-content:center;justify-items:start;gap:.22rem;
 margin:0;padding:clamp(.65rem,3vw,1.45rem);text-align:start;background:none;
}
#bathroom-fittings .shattaf-spotlight strong{font-size:clamp(1.05rem,4.7vw,2.1rem);line-height:1.26}
#bathroom-fittings .shattaf-spotlight small:not(.shattaf-kicker){font-size:clamp(.69rem,2.6vw,.93rem);color:#e0ccb4}
#bathroom-fittings .shattaf-spotlight .shattaf-kicker{font-size:clamp(.65rem,2.5vw,.8rem);color:#ddbb91}
#bathroom-fittings .shattaf-spotlight .shattaf-from{margin-block-start:.34rem;color:#f2d3ab;font-weight:700}
.shattaf-spotlight:focus-visible,.shattaf-alt-card:focus-visible{outline:2px solid #b0864f;outline-offset:3px}
.shattaf-alternatives{margin:1rem 0;padding:.85rem;border:1px solid #c8b698;border-radius:13px;
 background:#f7f0e2;color:#33271c;text-align:start}
.shattaf-alternatives h2{margin:0 0 .23rem;font-size:1.1rem;color:#38291c}
.shattaf-alternatives p{margin:0 0 .64rem;font-size:.81rem;line-height:1.5;color:#614f3f}
.shattaf-alt-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.5rem}
.shattaf-alt-card{min-width:0;display:flex;align-items:center;gap:.48rem;padding:.38rem;
 border:1px solid #cfbea4;border-radius:9px;color:#33271c;background:#fffaf0;text-decoration:none}
.shattaf-alt-card img{width:clamp(31px,11vw,56px);height:auto;aspect-ratio:790/988;object-fit:cover;border-radius:5px}
.shattaf-alt-card bdi{font-size:clamp(.64rem,2.65vw,.86rem);overflow-wrap:anywhere}
"""
SELECT = """
(() => {
  const panel = document.getElementById("shattaf-mixer");
  if (!panel) return;
  const finish = {black: "BLACK", "rose-gold": "ROSE GOLD"}[new URLSearchParams(location.search).get("finish")];
  const options = [...panel.querySelectorAll("button[data-color]")];
  if (typeof finish === "string")
    options.find(option => option.dataset.color === finish)?.click();
})();
"""



SEO_DESCRIPTION = (
    "خلاط تواليت جداري مع شطّاف من SAAD، صنع في إيطاليا. طقم كامل بستة ألوان، "
    "مع خرطوم وحامل مدمج يجنّبك ثقوب حامل منفصل. لخطي ماء بارد وساخن."
)


def describe_for_search(document):
    document, n = re.subn(
        r'(<meta name="description" content=")[^"]*(")',
        lambda m: m[1]+escape(SEO_DESCRIPTION, quote=True)+m[2], document, count=1)
    if n != 1:
        raise ValueError("Missing Shattaf product search summary")
    def update(m):
        node = json.loads(m[2])
        if node.get("@type") != "Product" or node.get("sku") != SLUG:
            return m[0]
        node["alternateName"] = ["Shattaf Mixer", "خلاط تواليت جداري مع شطّاف"]
        return m[1]+dump(node)+"</script>"
    return re.sub(r'(<script[^>]*type="application/ld\+json"[^>]*>)(.*?)</script>',
                  update, document, flags=re.S)


# Keep the original cart product and the six existing variant keys. Model links
# select those exact variants instead of manufacturing new inventory records.
LUXURY_MODELS = (
    ("CHROME-1", "SD50102 C"),
    ("CHROME-2", "M2408C-F"),
    ("BLACK-1", "M2381B-F"),
    ("BLACK-2", "SD50103 MB"),
    ("GOLD-1", "A2066-G"),
    ("GOLD-2", "A3002-G"),
)
LUXURY_ROUTE = "/luxury-3-outlet/"
LUXURY_CARD_RE = re.compile(r'<a class="[^"]*\bmixer-product\b[^"]*" href="([^"]+)">.*?</a>', re.S)
LUXURY_PICK = """
document.addEventListener("DOMContentLoaded", () => {
  const panel = document.getElementById("luxury-3-outlet");
  if (!panel) return;
  const options = [...panel.querySelectorAll("button[data-luxury-model]")];
  const model = panel.querySelector(".product-model-name bdi");
  const image = panel.querySelector(".product-image > img");
  if (!model || options.length !== 6) return;
  for (const option of options) {
    option.addEventListener("click", () => {
      model.textContent = option.dataset.luxuryModel;
      if (image) image.alt = "خلاط مغسلة " + option.dataset.luxuryModel;
    });
  }
  const linkModel = new URLSearchParams(location.search).get("model");
  options.find(option => option.dataset.luxuryModel === linkModel)?.click();
}, { once: true });
"""


ITALIAN_BASIN_PAIR = ("/g-basin-mixer/", "/piano-basin-mixer/")


def place_italian_pair_below_curva(panel):
    wanted = {"/curva/", *ITALIAN_BASIN_PAIR}
    matches = [m for m in LUXURY_CARD_RE.finditer(panel) if m[1] in wanted]
    if len(matches) != len(wanted) or {m[1] for m in matches} != wanted:
        raise ValueError("Expected one Curva card and one of each Italian basin mixer")
    cards = {m[1]: m[0] for m in matches}
    for match in reversed(matches):
        replacement = ""
        if match[1] == "/curva/":
            replacement = (match[0] + '\n<div class="cabinet-gallery italian-basin-pair" '
                           'style="grid-column:1/-1;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));'
                           'grid-auto-rows:auto;min-width:0;width:100%;margin:0">'
                           + "".join(cards[route] for route in ITALIAN_BASIN_PAIR) + "</div>")
        panel = panel[:match.start()] + replacement + panel[match.end():]
    return panel


def install_luxury_model_rows(out):
    from urllib.parse import quote

    product = out / "luxury-3-outlet/index.html"
    raw = product.read_text(encoding="utf-8")
    panel = get_panel(raw, "luxury-3-outlet")
    choices = dict(re.findall(
        r'<button\b[^>]*data-color="([^"]+)"[^>]*>\s*<img\b[^>]*src="([^"]+)"', panel))
    if set(choices) != {key for key, _ in LUXURY_MODELS}:
        raise ValueError("Expected the six original luxury mixer variants")
    for path in choices.values():
        if not path.startswith("/assets/") or not (out / path.lstrip("/")).is_file():
            raise ValueError(f"Missing original luxury model cover: {path}")
    price, = re.findall(r'<p class="price-tag">\$(\d+(?:\.\d+)?)</p>', panel)
    patched_panel = panel
    for key, model in LUXURY_MODELS:
        pattern = rf'(<button\b[^>]*data-color="{re.escape(key)}"\s+)aria-label="[^"]*"'
        updated, count = re.subn(pattern, lambda m:
            m[1]+f'data-luxury-model="{escape(model, quote=True)}" aria-label="{escape(model, quote=True)}"',
            patched_panel)
        if count != 1:
            raise ValueError(f"Expected one option for {model}")
        patched_panel = updated
    script = asset(out, "luxury-model-picker.js", LUXURY_PICK.encode())
    document = replace_once(raw, panel, patched_panel)
    product.write_text(replace_once(document, "</title>", f'</title>\n<script defer src="{script}"></script>'),
                       encoding="utf-8")

    new_cards = []
    for key, model in LUXURY_MODELS:
        label = f"خلاط مغسلة {model}"
        href = LUXURY_ROUTE + "?model=" + quote(model, safe="")
        new_cards.append(
            f'<a class="hero mixer-product" href="{href}" data-luxury-model-card="{escape(model, quote=True)}">'
            f'<img src="{choices[key]}" width="790" height="790" alt="{escape(label, quote=True)}" '
            'loading="lazy" decoding="async"><div class="mixer-product-copy">'
            f'<strong>خلاط مغسلة <bdi dir="ltr">{escape(model)}</bdi></strong>'
            f'<small><bdi lang="en" dir="ltr">Basin Mixer</bdi></small>'
            f'<span dir="ltr">${price}</span></div></a>')

    wanted = {LUXURY_ROUTE, "/wall-mixer-piano/", ROUTE}
    for path in (out / "mixers/index.html", out / "index.html"):
        source = path.read_text(encoding="utf-8")
        old = get_panel(source, "mixers")
        found = [m for m in LUXURY_CARD_RE.finditer(old) if m[1] in wanted]
        if len(found) != 3 or {m[1] for m in found} != wanted:
            raise ValueError(f"Expected three source cards in {path}")
        cards = {m[1]: m[0] for m in found}
        # Keep the Piano/Shattaf pair in two columns, then six models in a 3×2 grid.
        replacement = ('<div class="cabinet-gallery luxury-model-rows" '
                       'style="grid-column:1/-1;grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:auto;min-width:0;width:100%;margin:0">'
                       + cards["/wall-mixer-piano/"] + cards[ROUTE]
                       + '<div class="cabinet-gallery luxury-six-model-grid" '
                       'style="grid-column:1/-1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-auto-rows:auto;'
                       'min-width:0;width:100%;margin:0;gap:8px">'
                       + "".join(new_cards) + "</div></div>")
        change = old
        for match in reversed(found):
            change = change[:match.start()] + (replacement if match[1] == LUXURY_ROUTE else "") + change[match.end():]
        # Equal-height implicit tracks grow to the height of the full-width subgrid.
        # Size each row from its own cards without changing other collection grids.
        change, count = re.subn(r'<div class="cabinet-gallery">',
                                '<div class="cabinet-gallery" style="grid-auto-rows:auto">', change, count=1)
        if count != 1:
            raise ValueError(f"Missing luxury collection grid in {path}")
        change, count = re.subn(
            r'<(h[12]) data-screen-heading lang="en" dir="ltr">Trend Of Mixer</\1>',
            lambda m: f'<{m[1]} data-screen-heading lang="ar" dir="rtl" style="color:#efd6aa">'
                      f'مجوهرات <bdi lang="en" dir="ltr">SAAD</bdi></{m[1]}>',
            change, count=1)
        if count != 1:
            raise ValueError(f"Missing luxury collection heading in {path}")
        change, count = re.subn(
            r'(</h[12]></header>)(?:\s*<p class="catalog-intro">[^<]*</p>)?',
            lambda m: m[1] + '<p class="catalog-intro">ليست مجرد خلاطات، بل بصمة فخامة في مساحتك. '
            'استكشف أجرأ التصاميم من توقيع <bdi lang="en" dir="ltr">SAAD</bdi></p>',
            change, count=1)
        if count != 1:
            raise ValueError(f"Missing luxury collection intro in {path}")
        change = place_italian_pair_below_curva(change)
        source = replace_once(source, old, change)
        # Keep the one canonical family URL in the catalogue schema; query links
        # are shopping selections, not separate indexable product URLs.
        def order_schema(m):
            node = json.loads(m[2])
            if node.get("@type") != "CollectionPage" or node.get("url") != BASE + "/mixers/":
                return m[0]
            rows = node["mainEntity"]["itemListElement"]
            a, = [i for i, row in enumerate(rows) if row.get("url") == BASE + LUXURY_ROUTE]
            group = [next(row for row in rows if row.get("url") == BASE + route)
                     for route in ("/wall-mixer-piano/", ROUTE, LUXURY_ROUTE)]
            remaining = [row for row in rows if row not in group]
            rows[:] = remaining[:a] + group + remaining[a:]
            pair = [next(row for row in rows if row.get("url") == BASE + route)
                    for route in ITALIAN_BASIN_PAIR]
            rows[:] = [row for row in rows if row not in pair]
            curva, = [i for i, row in enumerate(rows) if row.get("url") == BASE + "/curva/"]
            rows[curva + 1:curva + 1] = pair
            for position, row in enumerate(rows, 1):
                row["position"] = position
            return m[1] + dump(node) + "</script>"
        source = re.sub(r'(<script[^>]*type="application/ld\+json"[^>]*>)(.*?)</script>',
                        order_schema, source, flags=re.S)
        path.write_text(source, encoding="utf-8")


def install_shattaf_listing(out):
    product = out / SLUG / "index.html"
    raw = product.read_text(encoding="utf-8")
    panel = get_panel(raw, SLUG)
    photos = {color: url for color, url in re.findall(
        r'data-gallery-color="([^"]+)" data-gallery-src="([^"]+)"', panel)}
    if set(photos) != {"GRAY", "CHROME", "BLACK", "GOLD", "ROSE GOLD", "BRUSHED GOLD"}:
        raise ValueError("Incomplete Shattaf finish images")
    css = asset(out, "shattaf-listing.css", CSS.encode())
    script = asset(out, "shattaf-finish-link.js", SELECT.encode())
    product.write_text(replace_once(describe_for_search(raw), "</title>", f'</title>\n<script defer src="{script}"></script>'),
                       encoding="utf-8")
    path = out / "bathroom-fittings/index.html"
    source = path.read_text(encoding="utf-8")
    old_panel = get_panel(source, "bathroom-fittings")
    start = re.compile(r'(<a\b[^>]*href="/shower-bar-double-round/"[^>]*>.*?</a>\s*</div>)(\s*<div class="cabinet-gallery drain-row">)', re.S)
    feature = (
        f'<a class="shattaf-spotlight" href="{ROUTE}?from=bathroom-fittings">'
        f'<div class="shattaf-spotlight-media"><img src="{photos["GRAY"]}" width="790" height="988" '
        'alt="خلاط شطّاف جداري رمادي مع الحامل المدمج" decoding="async" loading="lazy"></div>'
        '<div class="mixer-product-copy"><small class="shattaf-kicker">طقم إيطالي كامل</small>'
        f'<strong>{TITLE}</strong><small><bdi lang="en" dir="ltr">Shattaf Mixer</bdi></small>'
        '<small>شطّافة بحامل مدمج</small><span class="shattaf-from">من <bdi dir="ltr">$100</bdi></span>'
        '</div></a>'
    )
    changed, n = start.subn(lambda m:m[1]+feature+m[2], old_panel, count=1)
    if n != 1:
        raise ValueError("Expected round double shower bar immediately before the drain grid")
    source = replace_once(source, old_panel, changed)
    def listing(m):
        node = json.loads(m[2])
        if node.get("@type") != "CollectionPage" or urlsplit(node.get("url","")).path != "/bathroom-fittings/":
            return m[0]
        group = node["mainEntity"]
        entries = group["itemListElement"]
        i, = [i for i,x in enumerate(entries) if urlsplit(x["url"]).path == "/shower-bar-double-round/"]
        entries.insert(i+1, {"@type":"ListItem","url":BASE+ROUTE,"name":TITLE})
        for i, x in enumerate(entries, 1):
            x["position"] = i
        group["numberOfItems"] = len(entries)
        return m[1]+dump(node)+"</script>"
    source = re.sub(r'(<script[^>]*type="application/ld\+json"[^>]*>)(.*?)</script>',listing,source,flags=re.S)
    path.write_text(replace_once(source,"</title>",f'</title>\n<link rel="stylesheet" href="{css}">'),encoding="utf-8")

    install_luxury_model_rows(out)

    key = "milano-bidet-mixer"
    if key in OUT_OF_STOCK and OUT_OF_STOCK[key] is None:
        path = out / key / "index.html"
        source = path.read_text(encoding="utf-8")
        old_panel = get_panel(source, key)
        alternatives = []
        for finish, code, label in (("ROSE GOLD","rose-gold","روز جولد"),("BLACK","black","أسود")):
            alternatives.append(
                f'<a class="shattaf-alt-card" href="{ROUTE}?finish={code}">'
                f'<img src="{photos[finish]}" width="790" height="988" alt="" loading="lazy" decoding="async">'
                f'<bdi>{escape(label)}</bdi></a>')
        markup = (
            '<div class="shattaf-alternatives" role="group" aria-labelledby="shattaf-alt-title">'
            '<h2 id="shattaf-alt-title">بدائل لتكمّل طقمك</h2>'
            '<p>خلاط شطّاف مع حامل مدمج، بلون منفصل تختاره ليناسب طقم ميلانو.</p>'
            '<div class="shattaf-alt-grid">'+"".join(alternatives)+'</div></div>'
        )
        changed,n = re.subn(r'(<p class="product-description">.*?</p>)',lambda m:m[1]+markup,old_panel,count=1,flags=re.S)
        if n!=1:
            raise ValueError("Missing sold-out Milano product description")
        source = replace_once(source,old_panel,changed)
        path.write_text(replace_once(source,"</title>",f'</title>\n<link rel="stylesheet" href="{css}">'),encoding="utf-8")
