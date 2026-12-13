"""Publish the storefront's existing finish and stock data as single-page product groups."""

import json
import re
from html import unescape
from urllib.parse import urlencode

from stock_availability import stock_key

BASE = "https://saad1910.com"
PILOT = {
    "morix": "MORIX",
    "elevate": "Elevate",
    "basin-5109": "5109",
    "basin-mk": "MK",
    "basin-he": "HE",
    "cabinet-a621": "A621",
    "sr-deck-kitchen-faucet": "sr-deck-kitchen-faucet",
    "sr-wall-kitchen-faucet": "sr-wall-kitchen-faucet",
}
SNIPPETS = {
    "morix": "خلاط مغسلة توب موريكس MORIX، صنع في إيطاليا، بالأسود أو الرمادي. سعر القطعة 400 دولار، مع كفالة سعد 5 سنوات.",
    "elevate": "خلاط مغسلة إيليفيت Elevate، صنع في إيطاليا. ثلاثة تشطيبات: أسود، رمادي وذهبي مفرّش. سعر القطعة 350 دولار، مع كفالة سعد 5 سنوات.",
}
FINISH_LABEL = {
    "CHROME": "كروم",
    "GOLD": "ذهبي",
    "ROSE GOLD": "روز غولد",
    "BLACK": "أسود",
    "GRAY": "رمادي",
    "BRUSHED GOLD": "ذهبي مفرّش",
    "OIL": "زيتي",
    "WHITE": "أبيض",
    "CREAMY": "كريمي",
}
LD = re.compile(r'(<script\b[^>]*\btype="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)
DESCRIPTION = re.compile(r'(<meta\s+name="description"\s+content=")([^"]+)(")', re.I)


def product_group(slug, product, entry, blocked):
    url = f"{BASE}/{slug}/"
    if product.get("url") != url or not product.get("name"):
        raise ValueError(f"{slug}: product must match its canonical page")
    group = {
        key: value for key, value in product.items()
        if key not in {"@type", "sku", "offers", "color"}
    }
    group.update({
        "@type": "ProductGroup", "productGroupID": PILOT[slug],
        "variesBy": ["https://schema.org/color"],
    })
    if slug in SNIPPETS:
        group["description"] = SNIPPETS[slug]
        group["countryOfOrigin"] = {"@type": "Country", "name": "Italy"}
    prices, photos = entry["prices"], entry["images"]
    variants = []
    stock = {stock_key(finish) for finish in blocked or ()}
    for finish, price in prices.items():
        name = FINISH_LABEL[finish]
        photo = photos[finish]
        if (not isinstance(price, (int, float)) or not 0 < price < 10000
                or not re.fullmatch(r"/assets/[\w.-]+", photo, re.ASCII)):
            raise ValueError(f"{slug}: invalid price or photo for {finish}")
        link = url + "?" + urlencode({"color": finish})
        # The retailer's inventory identifies a line by its catalog key and finish.
        # Encode that existing pair as a stable unique SKU; never invent manufacturer IDs.
        key = slug + "-" + finish.lower().replace(" ", "-")
        available = blocked is not None and stock_key(finish) not in stock
        offer = {
            "@type": "Offer", "url": link, "priceCurrency": "USD", "price": price,
            "availability": "https://schema.org/" + ("InStock" if available else "OutOfStock"),
        }
        seller = product.get("offers", {}).get("seller")
        if seller:
            offer["seller"] = seller
        variant = {
            "@type": "Product", "@id": link + "#product", "url": link, "sku": key,
            "name": product["name"] + " · " + name, "color": name,
            "image": BASE + photo, "offers": offer,
        }
        if "description" in group:
            variant["description"] = group["description"]
        variants.append(variant)
    if len(variants) < 2:
        raise ValueError(f"{slug}: expected more than one offer")
    group["hasVariant"] = variants
    return group


def publish_product_variant_metadata(output):
    data = json.loads((output / "invitation-price-catalog.json").read_text(encoding="utf-8"))
    count = 0
    for slug in PILOT:
        path = output / slug / "index.html"
        page = path.read_text(encoding="utf-8")
        boundary = page.find("</head>")
        if boundary < 0:
            boundary = page.find('<div class="app"')
        if boundary < 0:
            raise ValueError(f"{slug}: storefront head not found")
        head = page[:boundary]
        canonical = f'<link rel="canonical" href="{BASE}/{slug}/">'
        if head.count(canonical) != 1:
            raise ValueError(f"{slug}: unexpected canonical URL")
        section = re.search(r'<section\b[^>]*\bid="' + slug + r'"[^>]*>(.*?)</section>', page, re.S)
        if not section:
            raise ValueError(f"{slug}: product section missing")
        finishes = {unescape(finish) for finish in re.findall(
            r'<button\b[^>]*\bdata-color="([^"]+)"', section[1], re.S)}
        entry = data["catalog"][slug]
        if finishes != set(entry["prices"]) or not set(entry["prices"]).issubset(entry["images"]):
            raise ValueError(f"{slug}: price and finish controls differ")
        for finish in finishes:
            if not (output / entry["images"][finish].lstrip("/")).is_file():
                raise ValueError(f"{slug}: no built photo for {finish}")
        products = [m for m in LD.finditer(head) if json.loads(m[2]).get("@type") == "Product"]
        if len(products) != 1:
            raise ValueError(f"{slug}: expected exactly one original Product")
        match, = products
        group = product_group(slug, json.loads(match[2]), entry, data["stock"].get(slug, []))
        count += len(group["hasVariant"])
        encoded = json.dumps(group, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        head = head[:match.start(2)] + encoded + head[match.end(2):]
        if slug in SNIPPETS:
            head, changed = DESCRIPTION.subn(lambda m: m[1]+SNIPPETS[slug]+m[3], head)
            if changed != 1:
                raise ValueError(f"{slug}: expected a single comparison snippet")
        path.write_text(head + page[boundary:], encoding="utf-8")
    return count
