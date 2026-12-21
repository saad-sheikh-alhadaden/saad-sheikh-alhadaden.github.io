"""Publish the approved Ferrari cover externally and genuine color photos inside."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from card_only_cover import set_attrs
from home_showcase import asset
from saad_image_sitemap import IMAGE, SITEMAP

SOURCE = Path(__file__).with_name("ferrari-media")
BASE = "https://saad1910.com"
PRODUCT = "/shower-ferrari/"
DIMS = {"width": 790, "height": 988}
LEGACY = "/assets/shower-ferrari-brushed-gold-1.webp"
CARD = re.compile(r'<a\b[^>]*\bhref="(?:https://saad1910\.com)?/shower-ferrari/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section\b[^>]*\bid="shower-ferrari"[^>]*>.*?</section>', re.S)
PHOTO = re.compile(r'(<button\b[^>]*\bdata-gallery-src="(/assets/shower-ferrari-(?:brushed-gold|gray)-[1-5]\.webp)"[^>]*>)(.*?</button>)', re.S)
HERO = re.compile(r'(<div class="product-image"[^>]*>\s*)(<img\b[^>]*>)')
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
CATALOG = re.compile(r'("shower-ferrari"\s*:\s*\{[^{}]*?"?images"?\s*:\s*)(\{[^{}]*\})([^{}]*\})')


def media(output):
    found = {}
    for file in sorted(SOURCE.glob("*.webp")):
        name = file.name
        suffix = file.stem.removeprefix("shower-ferrari-refresh-")
        found[suffix] = asset(output, name, file.read_bytes())
    expected = {"cover"} | {f"brushed-gold-{n}" for n in range(2, 6)} | {f"gray-{n}" for n in range(1, 6)}
    if set(found) != expected:
        raise ValueError("Incomplete Ferrari picture set")
    return found


def ferrari_catalog_images(main, output):
    photos = media(output)
    old = {"GRAY": "/assets/shower-ferrari-gray-1.webp", "BRUSHED GOLD": LEGACY}
    revised = {"GRAY": photos["gray-1"], "BRUSHED GOLD": photos["brushed-gold-2"]}

    def write(m):
        configuration = m[1] + m[3]
        if (json.loads(m[2]) != old or
                not re.search(r'"?defaultColor"?\s*:\s*"BRUSHED GOLD"', configuration)):
            raise ValueError("Unexpected Ferrari color configuration")
        return m[1] + json.dumps(revised) + m[3]

    main, count = CATALOG.subn(write, main)
    if count != 1:
        raise ValueError("Expected one Ferrari catalog record")
    return main


def install_ferrari_photos(output):
    photos = media(output)
    cover, hero = photos.pop("cover"), photos["brushed-gold-2"]
    changed = set()

    def update_card(m):
        def new_image(i):
            key = "data-deferred-card-src" if "data-deferred-card-src=" in i[0] else "src"
            return set_attrs(i[0], {key: cover, **DIMS}, ("srcset", "sizes"))
        card, count = re.subn(r'<img\b[^>]*\b(?:src|data-deferred-card-src)="' + re.escape(LEGACY) + r'"[^>]*>',
                              new_image, m[0])
        if count:
            changed.add(page.relative_to(output).as_posix())
            card = re.sub(r'<source\b[^>]*>', '', card)
        return card

    for page in output.rglob("index.html"):
        doc = page.read_text(encoding="utf-8")
        if LEGACY in doc:
            updated = CARD.sub(update_card, doc)
            if updated != doc:
                page.write_text(updated, encoding="utf-8")
    if "smart-showers/index.html" not in changed:
        raise ValueError(f"Ferrari category card was not found: {changed}")

    label = "لقطة أمامية لشاور فيراري · ذهبي مفرّش"
    def update_panel(panel):
        def update_hero(m):
            if LEGACY not in m[2]:
                raise ValueError("Unexpected Ferrari hero source")
            return m[1] + set_attrs(m[2], {"src": hero, "alt": label, **DIMS}, ("srcset", "sizes"))
        body, hero_count = HERO.subn(update_hero, panel[0], count=1)
        seen = []

        def update_photo(m):
            if m[2] == LEGACY:
                # The sender included an exact duplicate of the exterior cover.
                seen.append("cover")
                return ""
            suffix = Path(m[2]).stem.removeprefix("shower-ferrari-")
            path = photos[suffix]
            seen.append(suffix)
            thumb, count = re.subn(r'<img\b[^>]*>', lambda i: set_attrs(i[0], {"src": path}, ("srcset", "sizes")), m[3])
            if count != 1:
                raise ValueError("Missing Ferrari gallery thumbnail")
            return set_attrs(m[1], {"data-gallery-src": path, "data-width": 790, "data-height": 988,
                                    "aria-pressed": str(path == hero).lower()}) + thumb

        body, count = PHOTO.subn(update_photo, body)
        if hero_count != 1 or count != 10 or len(set(seen)) != 10 or set(seen) != (set(photos) | {"cover"}):
            raise ValueError(f"Unexpected Ferrari gallery: {seen}")
        return body

    target = output / "shower-ferrari/index.html"
    doc, count = PANEL.subn(update_panel, target.read_text(encoding="utf-8"))
    if count != 1:
        raise ValueError("Expected one Ferrari product section")

    def update_schema(m):
        record = json.loads(m[2])
        if record.get("url") != BASE + PRODUCT:
            raise ValueError("Unexpected Ferrari schema identity")
        record["image"] = [BASE + path for path in photos.values()]
        return m[1] + json.dumps(record, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + m[3]

    doc, schema_count = SCHEMA.subn(update_schema, doc)
    doc, share_count = re.subn(r'(<meta\b[^>]*(?:property="og:image"|name="twitter:image")[^>]*content=")'
                               + re.escape(BASE) + r'/assets/shower-ferrari-(?:brushed-gold|gray)-1\.webp"',
                               lambda m: m[1] + BASE + cover + '"', doc)
    if schema_count != 1 or share_count != 2:
        raise ValueError(f"Unexpected Ferrari metadata: {schema_count}, {share_count}")
    target.write_text(doc, encoding="utf-8")

    sitemap = output / "product-images.xml"
    tree = ET.parse(sitemap)
    loc, image, image_loc = f"{{{SITEMAP}}}loc", f"{{{IMAGE}}}image", f"{{{IMAGE}}}loc"
    stale = re.compile(re.escape(BASE) + r"/assets/shower-ferrari-(?:brushed-gold|gray)-[1-5]\.webp")
    removed = 0
    for node in tree.getroot():
        if node.findtext(loc) != BASE + PRODUCT:
            continue
        for photo in node.findall(image):
            if stale.fullmatch(photo.findtext(image_loc) or ""):
                node.remove(photo)
                removed += 1
    if removed:
        ET.register_namespace("", SITEMAP)
        ET.register_namespace("image", IMAGE)
        tree.write(sitemap, encoding="utf-8", xml_declaration=True)
