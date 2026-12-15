"""Synchronize GROHE frame pricing in legacy Cloudflare build inputs."""
import json
import re
from urllib.parse import parse_qs, urlsplit

from home_showcase import asset

SLUG = "grohe-cistern"
FRAMES = {"without-plate": (115, 135), "with-plate": (140, 160)}
CATALOG = re.compile(r'(?<=src=")/assets/storefront-catalog-[a-f0-9]+\.js(?=")')
RECORD = re.compile(r'(?m)^(\s*"grohe-cistern":\s*)(\{[^\n]*\})(?=,?$)')
SCHEMA = re.compile(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)


def revised_amount(package, before):
    old, new = FRAMES[package]
    if before not in (old, new):
        raise ValueError(f"Unexpected GROHE frame price for {package}: {before}")
    return new


def publish_cistern_prices(out):
    changed = {}

    def record(m):
        product = json.loads(m[2])
        for package in FRAMES:
            variant = "frame|" + package
            product["prices"][variant] = revised_amount(package, product["prices"][variant])
        return m[1] + json.dumps(product, ensure_ascii=False).replace("<", "\\u003c")

    def catalog(m):
        url = m[0]
        if url not in changed:
            source = (out / url.lstrip("/")).read_text()
            source, count = RECORD.subn(record, source)
            if count != 1:
                raise ValueError(f"Expected one GROHE cistern record in {url}")
            changed[url] = asset(out, "storefront-catalog.js", source.encode())
        return changed[url]

    for path in out.rglob("index.html"):
        original = path.read_text()
        updated = CATALOG.sub(catalog, original)
        if updated != original:
            path.write_text(updated)
    if not changed:
        raise ValueError("No storefront catalog was updated")

    page = out / SLUG / "index.html"
    seen = set()

    def schema(m):
        data = json.loads(m[2])
        if data.get("@type") != "Product" or data.get("sku") != SLUG:
            return m[0]
        for offer in data["offers"]:
            options = parse_qs(urlsplit(offer["url"]).query)
            if options.get("form") != ["frame"]:
                continue
            package = options["package"][0]
            offer["price"] = revised_amount(package, offer["price"])
            seen.add(package)
        return m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + m[3]

    updated = SCHEMA.sub(schema, page.read_text())
    if seen != set(FRAMES):
        raise ValueError("Missing GROHE frame offers on the product page")
    page.write_text(updated)
