"""Apply the granite catalog layout to archived storefront pages."""
from pathlib import Path
import re
import hashlib
import json
import shutil
import subprocess
import sys

import catalog_routes
import milano_brand
import product_detail

ORDER = (
    "granite-black-gray-60x50",
    "granite-white-gray",
    "granite-silver-gray",
    "granite-white-gold-gray",
    "granite-travertino",
    "granite-black-kadhabi-illuminated",
)
POSITION = {slug: index for index, slug in enumerate(ORDER)}
CARD = re.compile(r'<a class="hero mixer-product" href="/([^"/]+)/">.*?</a>', re.S)
GRID = re.compile(r'(<div class="cabinet-gallery" data-granite-cards>)((?:\s*' + CARD.pattern.replace('([^"/]+)', '[^"/]+') + r')+)(\s*</div>)', re.S)


STYLE = """<style id="granite-card-style">
[data-granite-cards] > .hero.mixer-product {
  display: flex;
  flex-direction: column;
  min-width: 0;
  background: #15120f;
  border-color: #70593c66;
}
[data-granite-cards] .mixer-product-copy {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: stretch;
  gap: 6px;
  padding: 12px clamp(9px, 2.6vw, 16px) 13px;
  border-top: 1px solid #9d7d4c40;
  border-bottom: 0;
  direction: rtl;
  text-align: right;
}
[data-granite-cards] .mixer-product-copy strong {
  display: block;
  color: #f5eee2;
  font-size: clamp(14px, 3.7vw, 19px);
  font-weight: 650;
  line-height: 1.45;
  overflow-wrap: anywhere;
}
[data-granite-cards] .mixer-product-copy small {
  display: block;
  margin-top: auto;
  color: #bcb2a4;
  white-space: normal;
  font-size: clamp(11px, 2.85vw, 13px);
  font-weight: 400;
  line-height: 1.45;
}
[data-granite-cards] .mixer-product-copy > span {
  display: block;
  margin-top: 2px;
  padding-top: 7px;
  border-top: 1px solid #9d7d4c40;
  color: #e1bd80;
  font-size: clamp(13px, 3.3vw, 16px);
  font-weight: 650;
  line-height: 1.35;
  font-variant-numeric: tabular-nums;
  text-align: right;
  white-space: normal;
}

[data-granite-cards] .mixer-product-copy .granite-card-sizes {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
[data-granite-cards] .granite-card-sizes bdi {
  padding: 2px 5px;
  border: 1px solid #9d7d4c65;
  border-radius: 5px;
  white-space: nowrap;
}
[data-granite-basin] > .granite-size-picker {
  position: sticky;
  top: var(--granite-header-offset, 57px);
  z-index: 4;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 6px 12px;
  padding: 8px 10px;
  background: #15120f;
  color: #f5eee2;
  border-bottom: 1px solid #9d7d4c65;
  font-size: 13px;
}
.granite-size-picker > strong {
  color: #bcb2a4;
  font-size: 12px;
  font-weight: 500;
}
.granite-size-picker .granite-size-options {
  display: flex;
  gap: 10px;
}
.granite-size-options > button {
  min-width: 88px;
  min-height: 44px;
  padding: 4px 8px;
  border: 0;
  border-bottom: 2px solid transparent;
  border-radius: 0;
  background: transparent;
  color: #f5eee2;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}
.granite-size-options > button[aria-pressed="true"] {
  border-bottom-color: #e1bd80;
  color: #e1bd80;
}
.granite-size-options > button:focus-visible {
  outline: 2px solid #f5eee2;
  outline-offset: 1px;
}
[data-granite-basin] > .granite-size-picker:has(.granite-size-options[data-photo-options]) {
  align-items: start;
}
.granite-size-options[data-photo-options] > button {
  display: grid;
  justify-items: center;
  gap: 3px;
  min-width: 100px;
  padding: 5px 8px;
  border: 1px solid #9d7d4c65;
  border-radius: 9px;
  color: #f5eee2;
}
.granite-size-options[data-photo-options] > button[aria-pressed="true"] {
  border-color: #e1bd80;
}
.granite-size-options[data-photo-options] img {
  display: block;
  width: 58px;
  height: 72px;
  object-fit: contain;
  border-radius: 4px;
}
.granite-size-options .granite-size-price {
  color: #e1bd80;
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}
[data-granite-basin]:has(.granite-size-options[data-photo-options]) > .product-info .store-variant-photos {
  display: none;
}

.granite-size-options:has([data-color="120x50"]) {
  gap: 4px;
}
.granite-size-options[data-photo-options]:has([data-color="120x50"]) > button {
  min-width: 0;
  padding-inline: 5px;
}
.granite-double-label {
  color: inherit;
  font-size: 10px;
}
</style>
<script>
document.addEventListener("DOMContentLoaded", () => {
  const header = document.querySelector(".app > header.top");
  if (header) {
    const syncHeaderOffset = () => {
      header.parentElement.style.setProperty("--granite-header-offset", header.offsetHeight + "px");
    };
    syncHeaderOffset();
    new ResizeObserver(syncHeaderOffset).observe(header);
  }

  if (typeof products === "undefined") return;
  for (const group of document.querySelectorAll(".granite-size-options")) {
    const product = products[group.closest("[data-granite-basin]").id];
    const buttons = [...group.querySelectorAll("button[data-color]")];
    if (!buttons.length || !buttons.every(({dataset: {color}}) =>
      product?.images?.[color] && typeof product?.prices?.[color] === "number")) continue;

    for (const button of buttons) {
      const size = button.dataset.color;
      const preview = document.createElement("img");
      preview.src = product.images[size];
      preview.alt = "";
      preview.width = 58;
      preview.height = 72;
      preview.loading = "lazy";
      const price = document.createElement("span");
      price.className = "granite-size-price";
      price.dir = "ltr";
      price.textContent = "$" + product.prices[size];
      button.prepend(preview);
      button.append(price);
    }
    group.dataset.photoOptions = "";
  }
});
</script>"""


DETAIL = re.compile(r'<section\b[^>]*\bdata-granite-basin\b[^>]*>.*?</section>', re.S)
SIZE_OPTIONS = re.compile(r'<p>اختر المقاس</p>\s*(<div class="options" aria-label="المقاس">.*?</div>)', re.S)
CARD_MEASUREMENTS = re.compile(r'<small><bdi lang="en" dir="ltr">([\d ×/]+) cm</bdi></small>')


def move_size_picker(match):
    section = match[0]
    options = SIZE_OPTIONS.search(section)
    if not options:
        return section
    buttons = options[1].replace('class="options"', 'class="granite-size-options" role="group"', 1)
    buttons = buttons.replace('class="option" ', '')
    picker = f'<div class="granite-size-picker"><strong>المقاس</strong>{buttons}</div>'
    section = section[:options.start()] + section[options.end():]
    return section.replace('<div class="product-image">', picker + '<div class="product-image">', 1)


def format_card_measurements(match):
    chips = "".join(f'<bdi>{size.strip()} سم</bdi>' for size in match[1].split("/"))
    return f'<small class="granite-card-sizes">{chips}</small>'



DOUBLE_MODELS = {
    "granite-white-gray",
    "granite-white-gold-gray",
    "granite-travertino",
    "granite-black-gray-60x50",
    "granite-silver-gray",
}
DOUBLE_SIZE = "120 × 50 سم"
DOUBLE_LABEL = f"{DOUBLE_SIZE} · Double"
DOUBLE_PRICE = 200
REGISTRY = re.compile(r'<script src="/(assets/storefront-[a-f0-9]+\.js)"')
CENTIMETRE_UNIT = re.compile(r'(\d)[^\S\r\n]*سم(?!\w)')
SIZE_LABEL = re.compile(r'>(?:المقاس|مقاس)(?:\s+(الكابينت|رأس الدش))?\s*[:：]?\s*(?=<|\d)')
MEASUREMENT_BDI = re.compile(r'<bdi>((?:Size:\s*)?\d[^<>]*?\bcm(?:\s*·\s*Double)?)</bdi>')


def format_measurements(html):
    # A few controls put the unit outside the isolated dimension.
    html = re.sub(r'(\d)</bdi>\s*سم(?!\w)', r'\1 cm</bdi>', html)
    html = CENTIMETRE_UNIT.sub(r'\1 cm', html)
    html = SIZE_LABEL.sub(
        lambda match: ">" + (f"{match[1]} · " if match[1] else "") + "Size: ", html,
    )
    html = re.sub(r'>اختر المقاس\s*(?=<)', '>Size:', html)
    html = html.replace('aria-label="المقاس"', 'aria-label="Size:"')
    html = re.sub(r'>Size\s+(?=\d)', '>Size: ', html)
    html = re.sub(
        r'Size: (<bdi\b[^>]*>)(?=\d)',
        r'\1Size: ',
        html,
    )
    html = re.sub(
        r'(<(?:p|strong|legend)\b[^>]*>(?:(?:الكابينت|رأس الدش) · )?)'
        r'(Size:(?:\s+\d[\d\s×/–.,-]*\s+cm)?)\s*(?=</)',
        r'\1<bdi lang="en" dir="ltr">\2</bdi>',
        html,
    )
    return MEASUREMENT_BDI.sub(r'<bdi dir="ltr">\1</bdi>', html)


def publish_measurements(root):
    registries = {}
    for page in root.rglob("*.html"):
        original = page.read_text(encoding="utf-8")
        updated = format_measurements(original)
        registry = REGISTRY.search(updated)
        if registry:
            path = registry[1]
            if path not in registries:
                source = (root / path).read_text(encoding="utf-8")
                revised = CENTIMETRE_UNIT.sub(r'\1 cm', source)
                if revised == source:
                    registries[path] = path
                else:
                    digest = hashlib.sha256(revised.encode()).hexdigest()[:12]
                    target = f"assets/storefront-{digest}.js"
                    (root / target).write_text(revised, encoding="utf-8")
                    registries[path] = target
            updated = updated.replace(path, registries[path])
        if updated != original:
            page.write_text(updated, encoding="utf-8")


def double_photo(slug):
    return f"/assets/{slug}-120x50-01.webp"


def update_double_registry(root, registry):
    source = (root / registry).read_text(encoding="utf-8")
    for slug in sorted(DOUBLE_MODELS):
        pattern = re.compile(rf'^(\s*"{slug}": )(\{{[^\n]*\}})(,)$', re.M)
        match = pattern.search(source)
        if not match:
            raise ValueError(f"Missing granite product in {registry}: {slug}")
        product = json.loads(match[2])
        product["images"]["120x50"] = double_photo(slug)
        product["prices"]["120x50"] = DOUBLE_PRICE
        product["colorLabels"]["120x50"] = DOUBLE_LABEL
        source = source[:match.start(2)] + json.dumps(product, ensure_ascii=False) + source[match.end(2):]
    revised = f"assets/storefront-{hashlib.sha256(source.encode()).hexdigest()[:12]}.js"
    (root / revised).write_text(source, encoding="utf-8")
    return revised


def add_double_option(section):
    slug = re.match(r'<section id="([^"]+)"', section)[1]
    if slug not in DOUBLE_MODELS or 'data-color="120x50"' in section:
        return section
    button = (f'<button type="button" data-color="120x50" aria-pressed="false">'
              f'<bdi dir="ltr">{DOUBLE_SIZE}</bdi><small class="granite-double-label">حوضين (Double)</small></button>')
    section, count = re.subn(
        r'(<div class="granite-size-options"[^>]*>.*?)(</div>)',
        lambda match: match[1] + button + match[2], section, count=1, flags=re.S,
    )
    if not count:
        raise ValueError(f"Missing granite size selector: {slug}")
    return re.sub(
        r'(<p class="product-description">.*?)(</p>)',
        lambda match: match[1] + f" مقاس {DOUBLE_SIZE} بيجي بحوضين (Double)." + match[2],
        section, count=1, flags=re.S,
    )


def update_double_card(card, slug):
    if slug not in DOUBLE_MODELS or DOUBLE_SIZE in card:
        return card
    card = card.replace('</small>', f'<bdi>{DOUBLE_LABEL}</bdi></small>', 1)
    return re.sub(r'(\$\d+–)\$\d+(</span></div></a>)',
                  lambda match: f"{match[1]}${DOUBLE_PRICE}{match[2]}", card)


COVER_80_MODELS = {
    "granite-black-kadhabi-rounded-illuminated",
    "granite-pearl-white-rounded-illuminated",
}


def format_granite_card(match):
    slug = match[1]
    card = CARD_MEASUREMENTS.sub(format_card_measurements, match[0])
    if slug in COVER_80_MODELS:
        card = card.replace(f'/assets/{slug}-50x45-01.webp"', f'/assets/{slug}-80x50-01.webp"', 1)
        card = card.replace('، 50 × 45 سم"', '، 80 × 50 سم"', 1)
    return update_double_card(card, slug)


def order_cards(match):
    cards = list(CARD.finditer(match[2]))
    cards.sort(key=lambda card: POSITION.get(card[1], len(ORDER)))
    return match[1] + "".join(format_granite_card(card) for card in cards) + match[3]


BASIN_DETAIL = re.compile(
    r'<section id="((?:cabinet-|granite-)[^"]+|[^"]+-porcelain-basin|'
    r'wudu-basin|(?:square|round)-wall-hung-basin)" class="vanity-detail"[^>]*>.*?</section>',
    re.S,
)
GRANITE_FINISHES = {
    "granite-black-gray-60x50": "BLACK WITH GRAY VEINING",
    "granite-white-gray": "WHITE WITH GRAY VEINING",
    "granite-silver-gray": "SILVER GRAY",
    "granite-white-gold-gray": "WHITE WITH GOLD & GRAY VEINING",
    "granite-travertino": "TRAVERTINO",
    "granite-black-kadhabi": "KADHABI BLACK",
    "granite-pearl-white": "PEARL WHITE",
    "granite-tundra-gray": "TUNDRA GRAY",
}


def format_basin_finish(match):
    slug, section = match[1], match[0]
    if slug.startswith("granite-"):
        finish = next((value for prefix, value in GRANITE_FINISHES.items()
                       if slug == prefix or slug.startswith(prefix + "-")), None)
        if finish and 'data-basin-finish' not in section:
            label = f'<p data-basin-finish>اللون <bdi lang="en" dir="ltr">{finish.replace("&", "&amp;")}</bdi></p>'
            return re.sub(r'(<p class="product-description">.*?</p>)',
                          lambda desc: desc[0] + label, section, count=1, flags=re.S)
        return section
    if slug.startswith("cabinet-"):
        section = re.sub(r'(<button\b[^>]*\bdata-color="[^"]+"[^>]*>)[^<]*(<bdi[^>]*>[^<]+</bdi></button>)',
                         r'\1\2', section)
        return re.sub(r'(<p>اللون\s*<bdi[^>]*>[^<]+</bdi>)[^<]*(</p>)', r'\1\2', section)
    return re.sub(r'<p>اللون\s+أبيض</p>', '<p>اللون <bdi lang="en" dir="ltr">WHITE</bdi></p>', section)


PEDESTAL_STYLE = """<style id="pedestal-display-style">
#freestanding-pedestal-basins .pedestal-heading {
  display: grid;
  gap: .4rem;
  margin-block-end: 1rem;
  line-height: 1.2;
}
.pedestal-heading > bdi {
  font-size: clamp(1.2rem, 5.1vw, 2rem);
}
.pedestal-heading > span {
  font-size: clamp(.95rem, 3.8vw, 1.3rem);
  font-weight: 500;
  color: #d8b58d;
}
.velato-feature > .pedestal-feature-copy {
  gap: .22rem;
  padding: clamp(.65rem, 2.3vw, 1rem) .75rem;
}
.pedestal-cover-preview {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 2px;
  border-block-start: 1px solid #9c7656;
  background: #403127;
}
.pedestal-cover-preview img {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 790 / 988;
  object-fit: cover;
}
@media (min-width: 700px) {
  .pedestal-cover-preview { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}
:is([data-pedestal-cards], [data-vessel-cards]).cabinet-gallery {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: clamp(7px, 2vw, 16px);
  align-items: stretch;
}
:is([data-pedestal-cards], [data-vessel-cards]) > .hero.mixer-product {
  display: flex;
  flex-direction: column;
  min-width: 0;
  margin: 0;
  background: #15120f;
  grid-column: auto;
}
:is([data-pedestal-cards], [data-vessel-cards]) > .hero.mixer-product > img {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 790 / 988;
  object-fit: cover;
}
:is([data-pedestal-cards], [data-vessel-cards]) > .hero.mixer-product::after,
[data-pedestal-detail] > .product-image::after,
.vanity-detail[id$="-decorative-vessel-basin"] > .product-image::after {
  content: none;
}
:is([data-pedestal-cards], [data-vessel-cards]) .mixer-product-copy {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: stretch;
  justify-content: flex-start;
  gap: .3rem;
  padding: clamp(8px, 2vw, 14px);
  border-bottom: 0;
  text-align: right;
}
:is([data-pedestal-cards], [data-vessel-cards]) .mixer-product-copy strong,
:is([data-pedestal-cards], [data-vessel-cards]) .mixer-product-copy small {
  display: block;
  white-space: normal;
  overflow-wrap: anywhere;
  line-height: 1.35;
}
:is([data-pedestal-cards], [data-vessel-cards]) .mixer-product-copy strong {
  font-size: clamp(13px, 3.45vw, 18px);
  min-height: 2.7em;
  color: #f5eee2;
}
:is([data-pedestal-cards], [data-vessel-cards]) .mixer-product-copy small {
  font-size: clamp(11px, 2.85vw, 14px);
  color: #bcb2a4;
}
:is([data-pedestal-cards], [data-vessel-cards]) .mixer-product-copy > span {
  margin-top: auto;
  padding-top: .35rem;
  border-top: 1px solid #9d7d4c40;
  font-size: clamp(11px, 2.8vw, 16px);
  color: #e1bd80;
  text-align: right;
}

[data-vessel-cards].cabinet-gallery {
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin-block-end: .5rem;
}
#decorative-vessel-basins > h1 > bdi {
  display: inline-block;
  margin-block-start: .2em;
  color: #d1b68e;
  font-size: clamp(.9rem, 3.6vw, 1.32rem);
  font-weight: 500;
  line-height: 1.35;
}
[data-vessel-cards] .mixer-product-copy {
  padding: clamp(6px, 1.8vw, 14px);
}
[data-vessel-cards] .mixer-product-copy strong {
  min-height: 0;
}
[data-vessel-cards] .mixer-product-copy > span {
  padding-block-start: .3rem;
}
.vanity-detail[id$="-decorative-vessel-basin"] .product-info > .fixed-finish {
  text-align: left;
}
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="blue"] { --store-finish: #149cbe; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="yellow"] { --store-finish: #f2c327; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="navy blue"] { --store-finish: #435c6d; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="craig"] { --store-finish: #c5af94; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="gray & white"] { --store-finish: linear-gradient(90deg, #78787a 50%, #fff 50%); }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="marble white"] { --store-finish: linear-gradient(135deg, #f4f0e8 39%, #929399 45%, #f4f0e8 55%); }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="matt brown"] { --store-finish: #624637; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="matt grey"] { --store-finish: #656567; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="grey"] { --store-finish: #726c66; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="glossy black"] { --store-finish: linear-gradient(135deg, #141416 35%, #77777b 48%, #141416 62%); }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="pink"] { --store-finish: #d89fa9; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="light emperador"] { --store-finish: #ae906c; }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="chinoiserie"] { --store-finish: linear-gradient(90deg, #23558b 50%, #f8f5ee 50%); }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="translucent black"] { --store-finish: linear-gradient(135deg, #252427, #727078, #252427); }
.vanity-detail[id$="-decorative-vessel-basin"] .fixed-finish-chip[data-color="champagne pink"] { --store-finish: #d69e86; }
</style>"""


PORCELAIN_STYLE = """<style id="porcelain-display-style">
#porcelain .hero.mixer-product::after,
.vanity-detail:is([id$="-porcelain-basin"], #wudu-basin, #square-wall-hung-basin, #round-wall-hung-basin) > .product-image::after {
  content: none;
}
#porcelain .basin-model-code {
  grid-column: 1 / -1;
  color: var(--muted);
  font-size: clamp(11px, 3vw, 14px);
  text-align: right;
}
#porcelain .basin-model-code + small {
  color: var(--muted);
  white-space: normal;
}
</style>"""


PEDESTAL_COLLECTION = re.compile(
    r'(<section class="panel" id="freestanding-pedestal-basins"[^>]*>)'
    r'<h1>مغاسل برميل ديكور<br>(<bdi[^>]*>.*?</bdi>)</h1>'
    r'(\s*<div class="cabinet-gallery" data-pedestal-cards>(.*?))(?=</div>\s*<a class="contact-card")',
    re.S,
)


def format_pedestal_collection(markup):
    collection = PEDESTAL_COLLECTION.search(markup)
    if not collection:
        return markup
    covers = [
        re.search(r'<img\b[^>]*>', card[0])[0]
        for card in CARD.finditer(collection[4])
    ][:4]
    preview = '<div class="pedestal-cover-preview" aria-hidden="true">' + ''.join(
        re.sub(r' alt="[^"]*"', ' alt="" loading="lazy"', cover, count=1) for cover in covers
    ) + '</div>'
    markup = PEDESTAL_COLLECTION.sub(
        lambda match: match[1] + '<h1 class="pedestal-heading">' + match[2]
        + '<span>مغاسل برميل ديكور</span></h1>' + match[3],
        markup, count=1,
    )
    return re.sub(
        r'(<a class="velato-feature" href="/freestanding-pedestal-basins/">.*?)'
        r'(?:<small>استعرض المغاسل</small>)?(</span>)(</a>)',
        lambda match: match[1] + match[2] + preview + match[3],
        markup, count=1, flags=re.S,
    )


def format_pedestal_section(match):
    section = match[0]
    if 'href="/freestanding-pedestal-basins/"' not in section or 'data-pedestal-detail' in section:
        return section
    return section.replace('class="vanity-detail"', 'class="vanity-detail" data-pedestal-detail', 1)


# These routes were confirmed as self-canonical on the public store.
OFFICIAL_CANONICAL_PATHS = """/
/01-decorative-vessel-basin/
/02-decorative-vessel-basin/
/03-decorative-vessel-basin/
/04-decorative-vessel-basin/
/05-decorative-vessel-basin/
/06-decorative-vessel-basin/
/07-decorative-vessel-basin/
/08-decorative-vessel-basin/
/09-decorative-vessel-basin/
/10-decorative-vessel-basin/
/11-decorative-vessel-basin/
/12-decorative-vessel-basin/
/13-decorative-vessel-basin/
/14-decorative-vessel-basin/
/15-decorative-vessel-basin/
/16-decorative-vessel-basin/
/17-decorative-vessel-basin/
/18-decorative-vessel-basin/
/19-decorative-vessel-basin/
/20-decorative-vessel-basin/
/21-decorative-vessel-basin/
/22-decorative-vessel-basin/
/23-decorative-vessel-basin/
/anello/
/antique-3in1-kitchen-mixer/
/antique/
/avatar/
/b005-decorative-vessel-basin/
/b1-decorative-vessel-basin/
/b15-decorative-vessel-basin/
/b16-decorative-vessel-basin/
/b2-decorative-vessel-basin/
/b4-decorative-vessel-basin/
/b5-decorative-vessel-basin/
/b6-decorative-vessel-basin/
/bathroom-fixtures-damascus/
/branches/
/bubbles-b-decorative-vessel-basin/
/bubbles-w-decorative-vessel-basin/
/cabinet-a609/
/cabinet-a611/
/cabinet-a619/
/cabinet-a621/
/cabinet-a624/
/cabinet-a630/
/cabinet-b604/
/cabinet-b630/
/cabinet-d608/
/cabinet-golf/
/cabinet-l101-w/
/cabinet-l601-w/
/cabinet-l800/
/cabinet-l850-h/
/cabinet-luxury/
/cabinet-omega/
/cabinet-s-t5030/
/cabinet-v1-leather/
/cabinet-v13/
/cabinet-v20/
/cabinet-v24/
/cabinet-vivion-dube/
/cabinet-vivion/
/cabinet-z605/
/cascata-oro-chrome-concealed-basin/
/cascata-oro-chrome-concealed-set/
/cascata-oro-chrome-concealed-shower/
/cascata-oro-concealed-basin/
/cascata-oro-concealed-set/
/cascata-oro-concealed-shower/
/cascata-oro-concealed-toilet/
/cobra-plus-2027/
/cobra/
/concealed-accessory/
/concealed-basin-mixer/
/concealed-sets/
/concealed-shower-mixer/
/concealed-shower-smartactive-cube/
/concealed-shower-smartactive-round/
/concealed-shower-smartcontrol-round/
/concealed-toilet-mixer/
/cube-2-outlet-concealed-shower/
/cube-3-outlet-concealed-shower/
/decorative-vessel-basins/
/die-freestanding-basin/
/digital-waterfall/
/dinosaur/
/dragon/
/eclipse-flow-concealed-basin/
/eclipse-flow-concealed-set/
/eclipse-flow-concealed-shower/
/elevate/
/encastre/
/fiamma-pro-kitchen-mixer/
/fima-galileo-kitchen-mixer/
/floor-ceiling-wall-mixers/
/floor-toilet-sofa/
/freestanding-pedestal-basins/
/gessi-meccanica-316-kitchen-mixer/
/gessi-venti-semi-pro/
/granite-basins/
/granite-black-gray-60x50/
/granite-black-kadhabi-illuminated/
/granite-black-kadhabi-rounded-illuminated/
/granite-pearl-white-rounded-illuminated/
/granite-silver-gray-illuminated/
/granite-silver-gray/
/granite-travertino-illuminated/
/granite-travertino/
/granite-tundra-gray-wudu/
/granite-white-gold-gray-illuminated/
/granite-white-gold-gray/
/granite-white-gray-illuminated/
/granite-white-gray-wudu/
/granite-white-gray/
/grohe-bath-spout/
/grohe-cistern/
/grohe-concealed-shower-mixer-body/
/grohe-concealed-toilet-mixer-body/
/grohe-essence-basin-mixer/
/grohe-essentials-master/
/grohe-flush-plate/
/grohe-tempesta-shattaf/
/grohe-universal-concealed-body/
/grohe-wall-outlet/
/grohe/
/grohtherm-smartcontrol/
/hand-shower-set/
/head-shower-a3/
/head-shower-c7/
/head-shower-ferrari/
/head-shower/
/java-mix-cube-kitchen-mixer/
/java-mix-cube-wall-kitchen-mixer/
/java-mix-mini-basin-mixer/
/java-mix-shower-mixer/
/java-mix-tall-mixer/
/java-mix-toilet-mixer/
/java-mix-wall-kitchen-mixer/
/java-mix/
/joyou-kitchen-mixer/
/kitchen-mixers-damascus/
/kitchen-mixers/
/lc-01-decorative-vessel-basin/
/like/
/love/
/lunaire-digital-blus-concealed-basin/
/lunaire-digital-blus-concealed-set/
/lunaire-digital-blus-concealed-shower/
/luxury-3-outlet/
/magic-360-kitchen-mixer/
/mamoli-kitchen-mixer/
/mcpoloo-117-kitchen-mixer/
/milano-quadro-kitchen-mixer/
/mixers/
/morix/
/nero-white-kitchen-mixer/
/nerodoro-kitchen-mixer/
/nobili-3in1-kitchen-mixer/
/octagon-concealed-basin/
/octagon-concealed-set/
/octagon-concealed-shower/
/origini/
/p005-decorative-vessel-basin/
/pelle/
/perle/
/piano-wall-kitchen-mixer/
/piega-freestanding-basin/
/plaiting/
/porcelain/
/prisma-freestanding-basin/
/r400-decorative-vessel-basin/
/r500-decorative-vessel-basin/
/rain-shower-head-304/
/rainshower-smartactive-hand-shower/
/rainshower-smartactive/
/rapido-smartbox/
/ray-ban-kitchen-mixer/
/revirs-porcelain-basin/
/roccia-freestanding-basin/
/round-wall-hung-basin/
/rs-kitchen-mixer/
/sea-shell/
/seven/
/shower-arm/
/shower-art/
/shower-elite/
/shower-ferrari/
/shower-fish/
/shower-hydro-nova/
/shower-jet/
/shower-lumina/
/shower-mcpoloo/
/shower-midas/
/shower-outlet-with-holder/
/shower-pure-plus/
/shower-ring-pro/
/shower-spa-pro-titanium/
/shower-spout/
/shower-vera/
/shurity-3in1-kitchen-mixer/
/slim/
/smart-showers/
/sphere-2-outlet-concealed-shower/
/square-wall-hung-basin/
/st-0047/
/st-007-kitchen-mixer/
/st-01-kitchen-mixer/
/st-111000/
/st-122dg/
/st-307840/
/st-47454-concealed-basin/
/st-56560/
/st-56570/
/st-685-kitchen-mixer/
/st-7900-porcelain-basin/
/st-7901-porcelain-basin/
/st-7902-porcelain-basin/
/st-7903-porcelain-basin/
/st-873-kitchen-mixer/
/st-885-kitchen-mixer/
/st-a811-g-porcelain-basin/
/st-b809-b-porcelain-basin/
/st-b809-g-porcelain-basin/
/st-bl-concealed-basin/
/st-d809-g-porcelain-basin/
/st-gr-concealed-basin/
/st-gr-concealed-set/
/st-gr-concealed-shower/
/st-gr-concealed-toilet/
/st-gu-concealed-toilet/
/st-r-concealed-basin/
/st-w101/
/st-w102/
/stick-kitchen-mixer/
/strass-kitchen-mixer/
/tall-mixer-aureo/
/tall-mixer-luxe/
/tall-mixer-velo/
/ultra-l/
/velato-concealed-basin/
/velato-concealed-set/
/velato-concealed-shower/
/velato-concealed-toilet/
/w12-decorative-vessel-basin/
/w13-decorative-vessel-basin/
/w16-decorative-vessel-basin/
/w17-decorative-vessel-basin/
/wall-mixer-piano/
/washbasins/
/wudu-basin/
/x5-decorative-vessel-basin/
/x6-decorative-vessel-basin/
/xb-decorative-vessel-basin/
/xw-decorative-vessel-basin/
/y005-decorative-vessel-basin/""".splitlines()

from html import unescape

MIRROR = "https://saad-customer-app.onrender.com"
PRIMARY = "https://saad1910.com"
CANONICAL = re.compile(r'<link\b(?=[^>]*\brel="canonical")(?=[^>]*\bhref="([^"]+)")[^>]*>', re.I | re.S)
PUBLIC_PATH = re.compile(r"/(?:[A-Za-z0-9._-]+/)*")


def normalize_mirror_seo(root, approved_routes):
    """Align mirror canonical tags without changing serving, assets or URLs."""
    count = 0
    for route in sorted(set(approved_routes)):
        if not PUBLIC_PATH.fullmatch(route) or any(t in ('.', '..') for t in route.split('/')):
            raise ValueError(f"Invalid confirmed canonical route: {route!r}")
        p = root / route.strip("/") / "index.html"
        if not p.is_file():
            continue
        html = p.read_text(encoding="utf-8")
        matches = list(CANONICAL.finditer(html))
        if len(matches) != 1 or unescape(matches[0][1]) != MIRROR + route:
            continue
        m = matches[0]
        html = html[:m.start(1)] + PRIMARY + route + html[m.end(1):]
        p.write_text(html, encoding="utf-8")
        count += 1
    # Retain all endpoints. Stop advertising competing sitemap URLs on this mirror.
    robots = root / "robots.txt"
    if count and robots.is_file():
        old = robots.read_text(encoding="utf-8")
        new = re.sub(r"(?mi)^Sitemap:[ \t]+https://saad-customer-app\.onrender\.com/(?:product-images|sitemap)\.xml[ \t]*\r?\n?", "", old)
        if old != new:
            robots.write_text(new, encoding="utf-8")
    return count


if __name__ == "__main__":
    publisher = Path(__file__).with_name("ray-ban") / "publish.py"
    subprocess.run([sys.executable, str(publisher), "--illuminated-granite"], check=True)
    root = Path("storefront")
    for slug in sorted(DOUBLE_MODELS):
        name = Path(double_photo(slug)).name
        shutil.copyfile(publisher.with_name(name), root / "assets" / name)
    for name in (
        "wudu-basin-white.webp",
        "square-wall-hung-basin-white.webp",
        "round-wall-hung-basin-white.webp",
        "st-7902-porcelain-basin-white.webp",
        "st-7900-porcelain-basin-white.webp",
        "st-7903-porcelain-basin-white.webp",
        "st-7901-porcelain-basin-white.webp",
    ):
        shutil.copyfile(publisher.parent.parent / name, root / "assets" / name)
    logo = Path(__file__).with_name("milano-italy-bronze.webp")
    logo_digest = hashlib.sha256(logo.read_bytes()).hexdigest()[:12]
    logo_name = f"{logo.stem}-{logo_digest}{logo.suffix}"
    shutil.copyfile(logo, root / "assets" / logo_name)
    logo_url = f"/assets/{logo_name}"
    registries = {}
    for page in root.rglob("index.html"):
        original = page.read_text(encoding="utf-8")
        updated = milano_brand.add_to_products(original, logo_url)
        updated = milano_brand.SECTION.sub(format_pedestal_section, updated)
        updated = format_pedestal_collection(updated)
        if any(marker in updated for marker in ('data-pedestal-cards', 'data-pedestal-detail', 'data-vessel-cards')) and 'id="pedestal-display-style"' not in updated:
            updated = updated.replace('<div class="app">', PEDESTAL_STYLE + '\n<div class="app">', 1)
        if '<section class="panel" id="porcelain"' in updated and 'id="porcelain-display-style"' not in updated:
            updated = updated.replace('<div class="app">', PORCELAIN_STYLE + '\n<div class="app">', 1)
        updated = BASIN_DETAIL.sub(format_basin_finish, updated)
        if not GRID.search(updated) and not DETAIL.search(updated):
            updated = product_detail.publish(updated)
            if updated != original:
                page.write_text(updated, encoding="utf-8")
            continue
        updated = DETAIL.sub(lambda match: add_double_option(move_size_picker(match)), GRID.sub(order_cards, updated))
        registry = REGISTRY.search(updated)
        if registry:
            original_registry = registry[1]
            if original_registry not in registries:
                registries[original_registry] = update_double_registry(root, original_registry)
            updated = updated.replace(original_registry, registries[original_registry])
        for original_label, display_label in (
            ("أسود مرخمة بالرمادي", "أسود مرخم رمادي"),
            ("أبيض مرخمة بالرمادي", "أبيض مرخم رمادي"),
            ("أبيض مرخمة دهبي ورمادي", "أبيض مرخم دهبي ورمادي"),
            ("أبيض مرخمة بالذهبي والرمادي", "أبيض مرخم دهبي ورمادي"),
        ):
            updated = updated.replace(original_label, display_label)
        if 'id="granite-card-style"' not in updated:
            updated = updated.replace('<div class="app">', STYLE + '\n<div class="app">', 1)
        updated = product_detail.publish(updated)
        if updated != original:
            page.write_text(updated, encoding="utf-8")
    publish_measurements(root)
    catalog_routes.publish(root)
    print(f"Render mirror: aligned {normalize_mirror_seo(root, OFFICIAL_CANONICAL_PATHS)} public canonical URLs.")
