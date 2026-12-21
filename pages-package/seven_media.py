"""Refresh the two SEVEN finish photos without changing its listing cover."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from card_only_cover import set_attrs
from home_showcase import asset

SOURCE = Path(__file__).with_name("seven-media")
BASE = "https://saad1910.com"
PRODUCT = "/seven/"
OLD = {"GRAY": "/assets/seven-gray.webp", "BRUSHED GOLD": "/assets/seven-brushed-gold.webp"}
NAMES = {"GRAY": "gray", "BRUSHED GOLD": "gold"}
DEFAULT = "BRUSHED GOLD"
PANEL = re.compile(r'<section id="seven"[^>]*>.*?</section>', re.S)
HERO = re.compile(r'(<div class="product-image"[^>]*>\s*)(<img\b[^>]*\bsrc="/assets/seven-(?:cover|gray|brushed-gold)\.webp"[^>]*>)')
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
CATALOG = re.compile(r'("seven": \{[^\n]*\n.*?)(\n  \},)', re.S)


def photos(output):
    paths = {}
    for color, slug in NAMES.items():
        name = f"seven-refresh-{slug}.webp"
        paths[color] = asset(output, name, (SOURCE / name).read_bytes())
    return paths


def seven_catalog_images(main, output):
    images = photos(output)

    def revise(m):
        entry = m[1]
        variants = re.search(r'images: (\{[^\n]+\})', entry)
        if not variants or json.loads(variants[1]) != OLD or f'defaultColor: "{DEFAULT}"' not in entry:
            raise ValueError(f"Unexpected SEVEN finish configuration: {entry}")
        return entry[:variants.start(1)] + json.dumps(images) + entry[variants.end(1):] + m[2]

    main, count = CATALOG.subn(revise, main)
    if count != 1:
        raise ValueError("Expected one SEVEN catalog record")
    return main


def install_seven_photos(output):
    images = photos(output)
    target = output / "seven/index.html"

    def panel(m):
        if 'data-gallery-src=' in m[0] or not all(f'data-color="{color}"' in m[0] for color in OLD):
            raise ValueError("Unexpected SEVEN gallery or finish controls")
        markup, count = HERO.subn(lambda h: h[1] + set_attrs(h[2], {
            "src": images[DEFAULT], "alt": "خلاط مغسلة 7 SEVEN · ذهبي مفرّش", "width": 790, "height": 988,
        }, ("srcset", "sizes")), m[0])
        if count != 1:
            raise ValueError("Expected one SEVEN gallery hero")
        return markup

    doc, count = PANEL.subn(panel, target.read_text(encoding="utf-8"))
    if count != 1:
        raise ValueError("Expected one SEVEN product panel")

    def schema(m):
        data = json.loads(m[2])
        if data.get("url") != BASE + PRODUCT:
            raise ValueError("Unexpected SEVEN schema identity")
        data["image"] = [BASE + path for path in images.values()]
        return m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m[3]

    doc, count = SCHEMA.subn(schema, doc)
    if count != 1:
        raise ValueError("Expected one SEVEN product record")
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
        raise ValueError("Duplicate SEVEN image-sitemap entries")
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
