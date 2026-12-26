"""Publish temporary stock restrictions without removing product images or listings."""
import json
import re
import subprocess
from html import escape, unescape
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit

# None marks the whole model. Variant names match the storefront catalog.
OUT_OF_STOCK = {
    "pelle": ["WHITE"],
    "nobili-3in1-kitchen-mixer": None,
    "prisma-freestanding-basin": None,
    "love": None,
    "seven": ["BRUSHED GOLD"],
    "dragon": ["GOLD", "GRAY"],
    "digital-waterfall": ["ROSE GOLD", "BRUSHED GOLD", "BRUSHED ROSE GOLD"],
    "milano-bidet-mixer": None,
    "wall-toilet-milano-1b": None,
    "wall-toilet-milano-1w": None,
    "cabinet-v13": None,
    "clearance-fn-91822h": None,
    "lunaire-digital-blus-concealed-basin": ["ROSE GOLD"],
    "tissue-holder": ["ROSE GOLD"],
    "deck-mount-soap-dispenser": ["BRUSHED GOLD", "GOLD", "ROSE GOLD", "GRAY"],
    "wall-towel-rack": ["GRAY"],
    "wall-toilet-round-ivore": None,
    "wall-toilet-st-b02": None,
    "wall-toilet-st-w08": None,
    "wall-toilet-st-w10": None,
    "wall-toilet-st-b09": None,
    "granite-pearl-white-rounded-illuminated": ["80x50"],
    "cabinet-v24": None,
    "cabinet-golf": ["CHARCOAL GRAY"],
    "b15-decorative-vessel-basin": None,
    "shower-mcpoloo": ["ROSE GOLD"],
    "cabinet-vivion": None,
    "cabinet-l101-w": None,
    "cabinet-a621": ["CREAMY", "GRAY", "BLACK", "WHITE"],
}
# Editorial covers not identical to the variant's product photo.
COVER_ALIASES = {"seven": {"/assets/seven-cover.webp": "BRUSHED GOLD"}}
COVER_PREFERENCE = {"digital-waterfall": "GRAY", "granite-pearl-white-rounded-illuminated": "60x50"}
LABEL = "نفدت الكمية"
RESTOCK = "سيتوفر مجدداً"

CARD = re.compile(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>\s*(?:<picture\b.*?</picture>|<img\b[^>]*>)', re.S)
CATALOG = re.compile(r'(?<=src=")/assets/storefront-catalog-[a-f0-9]+\.js(?=")')
CSS = """
.stock-card-mark{position:relative}
.stock-card-badge{position:absolute;inset-block-start:10px;inset-inline-start:10px;z-index:1;pointer-events:none;padding:.25em .6em;border:1px solid #8a7355;border-radius:6px;background:#201b17;color:#f3dec2;font-size:clamp(.65rem,2.1vw,.84rem);line-height:1.45;direction:rtl}
.stock-notice{margin:0 0 .45rem;color:inherit;font-size:.88rem;text-align:center}
[data-add-cart][data-stock-unavailable]{opacity:.64;cursor:not-allowed}
"""

def replace_once(text, old, updated):
    if text.count(old) != 1:
        raise ValueError(f"Expected a single stock hook for {old!r}, found {text.count(old)}")
    return text.replace(old, updated, 1)


def asset(output, name, suffix, text):
    content = text.encode("utf-8")
    relative = f"assets/{name}-{sha256(content).hexdigest()[:12]}.{suffix}"
    (output / relative).write_bytes(content)
    return "/" + relative


def stock_key(variant):
    return re.sub(r"-(BIDET|BOX)$", "", variant.strip().upper().split("|", 1)[0])


def available_covers(output, records):
    result = {}
    for key, blocked in OUT_OF_STOCK.items():
        if blocked is None:
            continue
        row = records[key]
        restricted = {stock_key(v) for v in blocked}
        images = row["images"]
        # Some products have one base price and no per-color price map.
        variants = row.get("prices") or images
        available = [v for v in variants if stock_key(v) not in restricted]
        sources = {path for variant, path in images.items() if stock_key(variant) in restricted}
        sources.difference_update(images[v] for v in available if v in images)
        sources.update(path for path, variant in COVER_ALIASES.get(key, {}).items()
                       if stock_key(variant) in restricted)
        candidates = [v for v in available if v in images and (output / images[v][1:]).is_file()]
        preferred = COVER_PREFERENCE.get(key)
        replacement = preferred if preferred in candidates else next(iter(candidates), None)
        if available and sources and not replacement:
            raise ValueError(f"No available cover photo for {key}")
        cover = images.get(replacement)
        # SEVEN's available gray card is deliberately separate from its new gray gallery photo.
        if key == "seven" and replacement == "GRAY":
            cover = "/assets/seven-gray.webp"
            if not (output / cover[1:]).is_file():
                raise ValueError("Missing unchanged SEVEN exterior image")
        result[key] = (available, sources, cover, row["name"], replacement)
    return result


def update_card(match, covers):
    full, href = match[0], match[1]
    url = urlsplit(unescape(href))
    if url.netloc and url.hostname != "saad1910.com":
        return full
    key = url.path.strip("/") or url.fragment
    if key not in OUT_OF_STOCK:
        return full
    start, body = full.split(">", 1)
    if 'class="' not in start:
        return full
    if key in covers:
        available, sources, cover, title, variant = covers[key]
        if available:
            if not cover or not any(f'"{p}"' in body or f'"{p} ' in body for p in sources):
                return full
            # A responsive source must never override the replacement <img>.
            body = re.sub(r"<source\b[^>]*>", "", body)
            alt = escape(f"{title} · {variant.replace('x', '×') if 'x' in variant and variant[0].isdigit() else variant}", quote=True)
            body = re.sub(r'<img\b[^>]*>', lambda m: re.sub(r'\balt="[^"]*"', f'alt="{alt}"',
                re.sub(r'(?<=\s)(src|data-deferred-card-src)="[^"]*"', lambda src: f'{src[1]}="{cover}"',
                    re.sub(r'\s+(?:srcset|sizes)="[^"]*"', '', m[0]))), body, count=1)
            return start + ">" + body
    start = start.replace('class="', 'class="stock-card-mark ', 1)
    return start + f'><span class="stock-card-badge">{LABEL}</span>' + body


def patch_script(script):
    restrictions = json.dumps(OUT_OF_STOCK, ensure_ascii=False)
    helper = f'''
const storefrontStock = {restrictions};
const stockUnavailable = (id, variant) => {{
  if (!Object.hasOwn(storefrontStock, id)) return false;
  const blocked = storefrontStock[id];
  const finish = String(variant ?? "").trim().toUpperCase().split("|", 1)[0].replace(/-(BIDET|BOX)$/, "");
  return blocked === null || blocked.some(value => String(value).trim().toUpperCase() === finish);
}};
'''
    script = replace_once(script, 'const cartKey =', helper + '\nconst cartKey =')
    script = replace_once(script, 'let cart = [];', 'let cart = [];\nlet stockCartAdjusted = false;')
    script = replace_once(script, 'const persistCart = () => {', '''const initialCartSize = cart.length;
cart = cart.filter(item => !stockUnavailable(itemProduct(item), item.color));
stockCartAdjusted = cart.length !== initialCartSize;
if (stockCartAdjusted) {
  try { localStorage.setItem(cartKey, JSON.stringify(cart)); } catch {}
}
const persistCart = () => {''')
    script = replace_once(script, 'function renderCart() {', '''function renderCart() {
  const section = document.getElementById("cart");
  if (stockCartAdjusted && section && !section.querySelector("[data-stock-cart-notice]")) {
    const notice = document.createElement("p");
    notice.dataset.stockCartNotice = "";
    notice.setAttribute("role", "status");
    notice.textContent = "تمت إزالة المنتجات التي نفدت كميتها من السلة.";
    section.querySelector("#cart-items")?.before(notice);
  }''')
    sync = '    const pendingPrice = product.prices?.[orderColor()] === null;'
    script = replace_once(script, sync, '''    const soldOut = stockUnavailable(id, orderColor());
''' + sync)
    script = replace_once(script, '    addButton.disabled = pendingPrice;', '''    addButton.disabled = pendingPrice || soldOut;
    addButton.toggleAttribute("data-stock-unavailable", soldOut);
    let notice = purchaseCard.querySelector("[data-stock-notice]");
    if (soldOut && !notice) {
      notice = document.createElement("p");
      notice.dataset.stockNotice = "";
      notice.className = "stock-notice";
      notice.setAttribute("role", "status");
      addButton.before(notice);
    }
    if (notice) {
      notice.hidden = !soldOut;
      notice.textContent = soldOut ? "سيتوفر مجدداً" : "";
    }''')
    script = replace_once(script, 'button.disabled = pendingPrice;\n    if (pendingPrice) {', '''button.disabled = pendingPrice || soldOut;
    if (soldOut) {
      addButton.textContent = "نفدت الكمية";
      return;
    }
    if (pendingPrice) {''')
    script = replace_once(script, 'function addCatalogItem(id, color, quantity) {',
                          'function addCatalogItem(id, color, quantity) {\n  if (stockUnavailable(id, color)) return;')
    hook = '  if (screen.querySelector("[data-clearance-finishes]")) {'
    script = replace_once(script, hook, '''  if (Array.isArray(storefrontStock[id]) && stockUnavailable(id, orderColor())) {
    const next = choices.find(choice => !stockUnavailable(id, choice.dataset.color)
      && product.images?.[choice.dataset.color] && product.prices?.[choice.dataset.color] !== null);
    next?.click();
  }
''' + hook)
    return script


PRODUCT_SCHEMA = re.compile(
    r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)


def mark_schema_out_of_stock(page):
    """Update only existing merchant offers on a fully sold-out product page."""
    def patch(match):
        data = json.loads(match[2])
        changed = False

        def mark(node):
            nonlocal changed
            if isinstance(node, dict):
                if node.get("@type") in ("Offer", "AggregateOffer"):
                    if node.get("availability") != "https://schema.org/OutOfStock":
                        node["availability"] = "https://schema.org/OutOfStock"
                        changed = True
                for field in ("offers", "hasVariant", "@graph"):
                    mark(node.get(field))
            elif isinstance(node, list):
                for child in node:
                    mark(child)

        mark(data)
        if not changed:
            return match[0]
        encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        return match[1] + encoded + match[3]

    return PRODUCT_SCHEMA.sub(patch, page, count=1)


GUIDE = "bathroom-fixtures-damascus"
GUIDE_OLD = "cabinet-v13"
GUIDE_NEW = "cabinet-l601-w"
GUIDE_OLD_IMG = "https://saad1910.com/assets/cabinet-v13-white.webp"
GUIDE_CARD = re.compile(r'<a class="(?:stock-card-mark )?card" href="/cabinet-v13/">.*?</a>', re.S)
GUIDE_SCHEMA = re.compile(r'(<script\b[^>]*\btype="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)


def refresh_damascus_guide(page, records, output):
    """Keep the one approved guide recommendation, preview and item data aligned."""
    restriction = OUT_OF_STOCK.get(GUIDE_NEW, ())
    if GUIDE_OLD not in OUT_OF_STOCK or OUT_OF_STOCK[GUIDE_OLD] is not None:
        return page
    if restriction is None or any(stock_key(v) == "WHITE" for v in restriction):
        print(f"Guide replacement is not available: {GUIDE_NEW}/WHITE")
        return page
    entry = records[GUIDE_NEW]
    price = entry["prices"]["WHITE"]
    photo = entry["images"]["WHITE"]
    if (not isinstance(price, (int, float)) or not 0 < price < 10000
            or not re.fullmatch(r"/assets/[a-zA-Z0-9._-]+", photo)
            or not (output / photo.lstrip("/")).is_file()):
        raise ValueError(f"Unverified guide replacement data: {GUIDE_NEW}")
    if not (output / GUIDE_NEW / "index.html").is_file():
        raise ValueError(f"Missing replacement product page: {GUIDE_NEW}")
    old = GUIDE_CARD.findall(page)
    if not old and page.count(f'href="/{GUIDE_NEW}/"') == 1 and GUIDE_OLD_IMG not in page:
        return page
    if len(old) != 1:
        raise ValueError("Expected one V13 guide card")
    full_image = "https://saad1910.com" + photo
    label = "مغسلة مع خزانة L601 W"
    amount = f"{price:g}"
    card = old[0].replace('class="stock-card-mark card"', 'class="card"')
    card = re.sub(r'<span class="stock-card-badge">[^<]*</span>', "", card, count=1)
    card = replace_once(card, f'href="/{GUIDE_OLD}/"', f'href="/{GUIDE_NEW}/"')
    card, src_count = re.subn(r'(\bsrc=")[^"]+"', lambda m: m[1]+full_image+'"', card, count=1)
    card, alt_count = re.subn(r'(\balt=")[^"]*"', lambda m: m[1]+escape(f"{label} {amount} دولار", quote=True)+'"', card, count=1)
    card = replace_once(card, "<bdi>V13</bdi>", "<bdi>L601 W</bdi>")
    card, price_count = re.subn(r'(<span class="price"><bdi dir="ltr">)[^<]+(</bdi>)',
                              lambda m: m[1] + amount + m[2], card, count=1)
    if (src_count, alt_count, price_count) != (1, 1, 1):
        raise ValueError("Guide card markup unexpectedly changed")
    page = replace_once(page, old[0], card)
    page = replace_once(page, f'<meta property="og:image" content="{GUIDE_OLD_IMG}">',
                        f'<meta property="og:image" content="{full_image}">')
    changes = 0

    def rewrite(match):
        nonlocal changes
        data = json.loads(match[2])
        if data.get("@type") != "CollectionPage" or data.get("url") != "https://saad1910.com/" + GUIDE + "/":
            return match[0]
        for item in data.get("mainEntity", {}).get("itemListElement", []):
            if item.get("url") == "https://saad1910.com/" + GUIDE_OLD + "/":
                item["url"] = "https://saad1910.com/" + GUIDE_NEW + "/"
                item["name"] = label
                changes += 1
        encoded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
        return match[1] + encoded + match[3]

    page = GUIDE_SCHEMA.sub(rewrite, page)
    if changes != 1:
        raise ValueError("Expected one matching product in the Damascus guide's item list")
    return page


def publish_stock_availability(output: Path):
    css = asset(output, "stock-availability", "css", CSS)
    catalog_names = {}
    main_url, = set(CATALOG.findall((output / "index.html").read_text()))
    extractor = Path(__file__).with_name("private-invitation") / "catalog.cjs"
    records = json.loads(subprocess.check_output(
        ["node", str(extractor), str(output / main_url[1:])], encoding="utf-8"))
    covers = available_covers(output, records)
    seen = set()
    for path in output.rglob("index.html"):
        original = path.read_text()
        model = path.parent.name
        page = refresh_damascus_guide(original, records, output) if path == output / GUIDE / "index.html" else original
        page = CARD.sub(lambda match: update_card(match, covers), page)
        if model in OUT_OF_STOCK and path.parent.parent == output:
            seen.add(model)
            if OUT_OF_STOCK[model] is None:
                section = re.compile(r'(<section\b[^>]*\bid="' + model + r'"[^>]*>)(.*?)(</section>)', re.S)
                def disable(m):
                    inner = re.sub(r'(<button\b[^>]*\bdata-add-cart\b[^>]*)(>)[^<]*(</button>)',
                                   lambda b: b[1] + ' disabled data-stock-unavailable>' + LABEL + b[3],
                                   m[2], count=1)
                    if inner == m[2]:
                        raise ValueError(f"No order button in {model}")
                    return m[1] + inner + m[3]
                page, count = section.subn(disable, page, count=1)
                if count != 1:
                    raise ValueError(f"No product section for {model}")
                page = mark_schema_out_of_stock(page)
        if page != original or model in OUT_OF_STOCK:
            page = page.replace("</title>", f'</title><link rel="stylesheet" href="{css}">', 1)
        def new_catalog(match):
            old = match[0]
            if old not in catalog_names:
                source = (output / old.lstrip("/")).read_text()
                catalog_names[old] = asset(output, "storefront-catalog", "js", patch_script(source))
            return catalog_names[old]
        page = CATALOG.sub(new_catalog, page)
        if page != original:
            path.write_text(page)
    if seen != set(OUT_OF_STOCK) or not catalog_names:
        raise ValueError(f"Incomplete storefront stock update: {seen!r}")
