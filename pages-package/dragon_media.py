"""Publish DRAGON's new exterior cover and its three separate color photos."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from card_only_cover import set_attrs
from home_showcase import asset

SOURCE = Path(__file__).with_name("dragon-media")
BASE = "https://saad1910.com"
PRODUCT = "/dragon/"
OLD = {color: f"/assets/dragon-{color.lower()}.webp" for color in ("GOLD", "GRAY", "BLACK")}
DEFAULT = "BLACK"
CARD = re.compile(r'<a\b[^>]*\bhref="(?:https://saad1910\.com)?/dragon/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section id="dragon"[^>]*>.*?</section>', re.S)
OLD_IMG = re.compile(r'<img\b[^>]*\b(?:src|data-deferred-card-src)="/assets/dragon-(?:cover|gray|gold|black)\.webp"[^>]*>')
HERO = re.compile(r'(<div class="product-image"[^>]*>\s*)(<img\b[^>]*\bsrc="/assets/dragon-(?:cover|gray|gold|black)\.webp"[^>]*>)')
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
CATALOG = re.compile(r'("dragon": \{[^\n]*\n.*?)(\n  \},)', re.S)
OPTIONS = re.compile(r'(<div class="options"[^>]*>)(.*?)(</div>)', re.S)
CHOICE = re.compile(r'(<button\b[^>]*\bdata-color="(GOLD|GRAY|BLACK)"[^>]*>)(.*?</button>)', re.S)
DIMS = {"width": 790, "height": 988}


def publish(output, slug):
    name = f"dragon-refresh-{slug}.webp"
    return asset(output, name, (SOURCE / name).read_bytes())


def photos(output):
    return {color: publish(output, color.lower()) for color in (DEFAULT, "GRAY", "GOLD")}


def dragon_catalog_images(main, output):
    images = photos(output)

    def revise(m):
        entry = m[1]
        variants = re.search(r'images: (\{[^\n]+\})', entry)
        if not variants or json.loads(variants[1]) != OLD or entry.count('defaultColor: "GRAY"') != 1:
            raise ValueError(f"Unexpected DRAGON finish configuration: {entry}")
        changed = entry[:variants.start(1)] + json.dumps(images) + entry[variants.end(1):]
        return changed.replace('defaultColor: "GRAY"', 'defaultColor: "BLACK"', 1) + m[2]

    main, count = CATALOG.subn(revise, main)
    if count != 1:
        raise ValueError("Expected one DRAGON catalog record")
    return main


def install_dragon_photos(output):
    images = photos(output)
    cover = publish(output, "cover")
    cover_alt = "غلاف خلاط مغسلة تنين DRAGON"
    card_pages = set()

    def update_card(m):
        def replace_cover(image):
            source = "data-deferred-card-src" if "data-deferred-card-src=" in image[0] else "src"
            return set_attrs(image[0], {source: cover, "alt": cover_alt, **DIMS}, ("srcset", "sizes"))

        html, count = OLD_IMG.subn(replace_cover, m[0], count=1)
        if count:
            card_pages.add(page.relative_to(output).as_posix())
            html = re.sub(r'<source\b[^>]*>', '', html)
            html = OLD_IMG.sub(replace_cover, html)
        return html

    for page in output.rglob("index.html"):
        original = page.read_text(encoding="utf-8")
        revised = CARD.sub(update_card, original)
        if revised != original:
            page.write_text(revised, encoding="utf-8")
    if not {"index.html", "mixers/index.html"} <= card_pages:
        raise ValueError(f"Missing DRAGON storefront cards: {card_pages}")

    def panel(m):
        if 'data-gallery-src=' in m[0]:
            raise ValueError("Unexpected legacy DRAGON gallery markup")
        html, count = HERO.subn(lambda h: h[1] + set_attrs(h[2], {
            "src": images[DEFAULT], "alt": "خلاط مغسلة تنين DRAGON · أسود", **DIMS,
        }, ("srcset", "sizes")), m[0])
        if count != 1:
            raise ValueError("Expected one DRAGON gallery hero")

        def options(o):
            buttons = {b[2]: set_attrs(b[1], {"aria-pressed": str(b[2] == DEFAULT).lower()}) + b[3]
                       for b in CHOICE.finditer(o[2])}
            if set(buttons) != set(images) or CHOICE.sub("", o[2]).strip():
                raise ValueError("Unexpected DRAGON finish controls")
            return o[1] + ''.join(buttons[c] for c in (DEFAULT, "GOLD", "GRAY")) + o[3]

        html, count = OPTIONS.subn(options, html)
        if count != 1:
            raise ValueError("Expected one group of DRAGON finishes")
        return html

    target = output / "dragon/index.html"
    doc, count = PANEL.subn(panel, target.read_text(encoding="utf-8"))
    if count != 1:
        raise ValueError("Expected one DRAGON product panel")
    doc, shared = re.subn(r'(<meta\b[^>]*(?:property="og:image"|name="twitter:image")[^>]*content=")https://saad1910\.com/assets/dragon-cover\.webp(")',
                          lambda m: m[1] + BASE + cover + m[2], doc)

    def schema(m):
        data = json.loads(m[2])
        if data.get("url") != BASE + PRODUCT:
            raise ValueError("Unexpected DRAGON schema identity")
        data["image"] = [BASE + path for path in images.values()]
        return m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m[3]

    doc, count = SCHEMA.subn(schema, doc)
    if (shared, count) != (2, 1):
        raise ValueError(f"Unexpected DRAGON image metadata: {(shared, count)}")
    target.write_text(doc, encoding="utf-8")

    sitemap = output / "product-images.xml"
    tree = ET.parse(sitemap)
    site_ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    image_ns = "http://www.google.com/schemas/sitemap-image/1.1"
    loc = f"{{{site_ns}}}loc"
    image = f"{{{image_ns}}}image"
    image_loc = f"{{{image_ns}}}loc"
    root = tree.getroot()
    nodes = [node for node in root if node.findtext(loc) == BASE + PRODUCT]
    if len(nodes) > 1:
        raise ValueError("Duplicate DRAGON image-sitemap entries")
    if nodes:
        node = nodes[0]
    else:
        node = ET.SubElement(root, f"{{{site_ns}}}url")
        ET.SubElement(node, loc).text = BASE + PRODUCT
    for old in node.findall(image):
        node.remove(old)
    for path in images.values():
        ET.SubElement(ET.SubElement(node, image), image_loc).text = BASE + path
    ET.register_namespace("", site_ns)
    ET.register_namespace("image", image_ns)
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
