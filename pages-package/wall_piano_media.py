"""Publish Wall Mixer Piano's new exterior cover and its four separate color photos."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from card_only_cover import set_attrs
from home_showcase import asset

SOURCE = Path(__file__).with_name("wall-piano-media")
BASE = "https://saad1910.com"
PRODUCT = "/wall-mixer-piano/"
OLD = {color: f"/assets/wall-mixer-piano-{color.lower()}.webp" for color in ("CHROME", "GOLD", "BLACK", "GRAY")}
DEFAULT = "GOLD"
CARD = re.compile(r'<a\b[^>]*\bhref="(?:https://saad1910\.com)?/wall-mixer-piano/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section id="wall-mixer-piano"[^>]*>.*?</section>', re.S)
OLD_IMG = re.compile(r'<img\b[^>]*\b(?:src|data-deferred-card-src)="/assets/wall-mixer-piano-(?:cover|gray|gold|black|chrome)\.webp"[^>]*>')
HERO = re.compile(r'(<div class="product-image"[^>]*>\s*)(<img\b[^>]*\bsrc="/assets/wall-mixer-piano-(?:cover|gray|gold|black|chrome)\.webp"[^>]*>)')
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
CATALOG = re.compile(r'("wall-mixer-piano"\s*:\s*\{[^{}]*?"?images"?\s*:\s*)(\{[^{}]*\})([^{}]*\})')
DIMS = {"width": 790, "height": 988}


def publish(output, slug):
    name = f"wall-piano-refresh-{slug}.webp"
    return asset(output, name, (SOURCE / name).read_bytes())


def photos(output):
    return {color: publish(output, color.lower()) for color in (DEFAULT, "CHROME", "BLACK", "GRAY")}


def wall_piano_catalog_images(main, output):
    images = photos(output)

    def revise(m):
        default = re.search(r'"?defaultColor"?\s*:\s*"([^"]+)"', m[1] + m[3])
        if json.loads(m[2]) != OLD or not default or default[1] != DEFAULT:
            raise ValueError("Unexpected Wall Mixer Piano finish configuration")
        return m[1] + json.dumps(images) + m[3]

    main, count = CATALOG.subn(revise, main)
    if count != 1:
        raise ValueError("Expected one Wall Mixer Piano catalog record")
    return main


def install_wall_piano_photos(output):
    images = photos(output)
    cover = publish(output, "cover")
    cover_alt = "غلاف خلاط جداري بيانو Wall Mixer Piano"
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
        raise ValueError(f"Missing Wall Mixer Piano storefront cards: {card_pages}")

    def panel(m):
        if 'data-gallery-src=' in m[0]:
            raise ValueError("Unexpected legacy Wall Mixer Piano gallery markup")
        html, count = HERO.subn(lambda h: h[1] + set_attrs(h[2], {
            "src": images[DEFAULT], "alt": "خلاط جداري بيانو Wall Mixer Piano · ذهبي", **DIMS,
        }, ("srcset", "sizes")), m[0])
        if count != 1:
            raise ValueError("Expected one Wall Mixer Piano gallery hero")

        if not all(f'data-color="{color}"' in html for color in OLD):
            raise ValueError("Missing Wall Mixer Piano finish controls")
        return html

    target = output / "wall-mixer-piano/index.html"
    doc, count = PANEL.subn(panel, target.read_text(encoding="utf-8"))
    if count != 1:
        raise ValueError("Expected one Wall Mixer Piano product panel")
    doc, shared = re.subn(r'(<meta\b[^>]*(?:property="og:image"|name="twitter:image")[^>]*content=")https://saad1910\.com/assets/wall-mixer-piano-cover\.webp(")',
                          lambda m: m[1] + BASE + cover + m[2], doc)

    def schema(m):
        data = json.loads(m[2])
        if data.get("url") != BASE + PRODUCT:
            raise ValueError("Unexpected Wall Mixer Piano schema identity")
        data["image"] = [BASE + path for path in images.values()]
        return m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m[3]

    doc, count = SCHEMA.subn(schema, doc)
    if (shared, count) != (2, 1):
        raise ValueError(f"Unexpected Wall Mixer Piano image metadata: {(shared, count)}")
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
        raise ValueError("Duplicate Wall Mixer Piano image-sitemap entries")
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

