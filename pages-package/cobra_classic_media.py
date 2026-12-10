"""Publish the replacement gallery and selected cover for the original Cobra only."""
from html import escape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from home_showcase import asset

SOURCE = Path(__file__).with_name("cobra-classic-media")
BASE = "https://saad1910.com"
PRODUCT = "/cobra/"
COLORS = {"GOLD": "ذهبي", "CHROME": "كروم", "GRAY": "رمادي", "WHITE": "أبيض", "BLACK": "أسود"}
COVER_ALT = "خلاط مغسلة كوبرا ذهبي بتدفّق الشلال"
VIEWS = ("لقطة مع تدفّق الشلال", "زاوية في الحمام", "تدفّق الماء على اليد",
         "تفاصيل المقبض", "لقطة علوية")
GOLD_VIEWS = ("الغلاف مع تدفّق الشلال", "لقطة جانبية مع تدفّق الشلال", "زاوية في الحمام",
              "تدفّق الماء على اليد", "لقطة علوية")
OLD_COVERS = {f'/assets/cobra-{color.lower()}.webp' for color in COLORS}
CARD = re.compile(r'<a\b[^>]*\bhref="/cobra/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section id="cobra-classic">.*?</section>', re.S)
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
CATALOG = re.compile(r'("cobra-classic": \{[^\n]*\n.*?)(\n  \},)', re.S)
OLD_IMAGE = re.compile(r'<img\b[^>]*\bsrc="/assets/cobra-(?:gray|gold|chrome|white|black)\.webp"[^>]*>')
CHOICE = re.compile(r'<button\b[^>]*\bdata-color="(GOLD|CHROME|GRAY|WHITE|BLACK)"[^>]*>')


def photos(output, thumbs=False):
    def publish(name):
        return asset(output, f"cobra-classic-{name}.webp", (SOURCE / f"{name}.webp").read_bytes())

    groups = {}
    for color, label in COLORS.items():
        views = GOLD_VIEWS if color == "GOLD" else VIEWS
        groups[color] = []
        for i, view in enumerate(views, 1):
            if not thumbs and i > 1:
                break
            key = f"{color.lower()}-{i:02}"
            full = publish(key)
            thumb = publish(key + "-thumb") if thumbs else None
            alt = COVER_ALT if color == "GOLD" and i == 1 else f"خلاط كوبرا · {label} · {view}"
            groups[color].append((full, thumb, alt))
    return groups


def cobra_classic_catalog_images(main, output):
    groups = photos(output)
    new = {color: images[0][0] for color, images in groups.items()}

    def update(match):
        entry = match[1]
        entry, n = re.subn(r'defaultColor: "GRAY"', 'defaultColor: "GOLD"', entry)
        images = re.search(r'images: (\{[^\n]*\})', entry)
        if n != 1 or not images or set(json.loads(images[1]).values()) != OLD_COVERS:
            raise ValueError("Unexpected original Cobra finish data")
        return entry[:images.start(1)] + json.dumps(new) + entry[images.end(1):] + match[2]

    new_main, count = CATALOG.subn(update, main)
    if count != 1:
        raise ValueError("Expected one classic Cobra catalog record")
    return new_main


def revised_img(tag, cover):
    tag = re.sub(r'\s+(?:srcset|sizes)="[^"]*"', '', tag)
    for attr, value in (("src", cover), ("alt", COVER_ALT), ("width", "790"), ("height", "988")):
        rx = rf'(\s{attr}=)"[^"]*"'
        if re.search(rx, tag):
            tag = re.sub(rx, lambda m: f'{m[1]}"{value}"', tag, count=1)
        else:
            tag = tag[:-1] + f' {attr}="{value}">'
    return tag


def install_cobra_classic_album(output):
    albums = photos(output, thumbs=True)
    cover = albums["GOLD"][0][0]
    entries = [(color, *photo) for color, group in albums.items() for photo in group]
    target = output / "cobra/index.html"
    cards = 0

    def revise_card(match):
        nonlocal cards
        new, count = OLD_IMAGE.subn(lambda m: revised_img(m[0], cover), match[0], count=1)
        cards += count
        return new

    for page in output.rglob("index.html"):
        original = page.read_text(encoding="utf-8")
        if 'href="/cobra/' not in original:
            continue
        revised = CARD.sub(revise_card, original)
        if revised != original:
            page.write_text(revised, encoding="utf-8")
    if cards < 2:
        raise ValueError("Expected the original Cobra cover in Collections and Top 10")

    buttons = []
    for color, path, thumb, label in entries:
        shown = "" if color == "GOLD" else " hidden"
        pressed = "true" if path == cover else "false"
        buttons.append(
            f'<button type="button" data-gallery-color="{color}" data-gallery-src="{path}" '
            f'data-width="790" data-height="988" aria-label="{escape(label, quote=True)}" '
            f'aria-pressed="{pressed}"{shown}><img src="{thumb}" width="200" height="250" '
            'alt="" loading="lazy" decoding="async"></button>'
        )
    gallery = '<div class="product-gallery" role="group" aria-label="صور المنتج">' + "".join(buttons) + "</div>"

    def update_panel(match):
        section, count = OLD_IMAGE.subn(lambda m: revised_img(m[0], cover), match[0], count=1)
        if count != 1 or 'class="product-gallery"' in section:
            raise ValueError("Unexpected classic Cobra product image markup")

        def select_color(m):
            return re.sub(r'aria-pressed="(?:true|false)"',
                          f'aria-pressed="{"true" if m[1]=="GOLD" else "false"}"', m[0])
        section, count = CHOICE.subn(select_color, section)
        if count != len(COLORS) or section.count('<div class="product-info">') != 1:
            raise ValueError("Unexpected classic Cobra product controls")
        return section.replace('<div class="product-info">', '<div class="product-info">' + gallery, 1)

    doc, count = PANEL.subn(update_panel, target.read_text(encoding="utf-8"))
    if count != 1:
        raise ValueError("Expected one classic Cobra product panel")
    doc, shared = re.subn(r'(<meta\b[^>]*(?:property="og:image"|name="twitter:image")[^>]*content=")[^"]+(")',
                          lambda m: m[1] + BASE + cover + m[2], doc)
    doc, labels = re.subn(r'(<meta\b[^>]*(?:property="og:image:alt"|name="twitter:image:alt")[^>]*content=")[^"]+(")',
                          lambda m: m[1] + escape(COVER_ALT, quote=True) + m[2], doc)

    def revise_schema(m):
        data = json.loads(m[2])
        if data.get("url") != BASE + PRODUCT:
            raise ValueError("Unexpected classic Cobra product schema")
        data["image"] = [BASE + path for _, path, _, _ in entries]
        return m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m[3]

    doc, count = SCHEMA.subn(revise_schema, doc)
    if (shared, labels, count) != (2, 2, 1):
        raise ValueError("Unexpected classic Cobra image metadata")
    target.write_text(doc, encoding="utf-8")
    # Keep historical URLs available, but remove their listing from this one product's sitemap entry.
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
        raise ValueError("Duplicate original Cobra image sitemap records")
    if nodes:
        node = nodes[0]
    else:
        node = ET.SubElement(root, f"{{{site_ns}}}url")
        ET.SubElement(node, loc).text = BASE + PRODUCT
    for old in node.findall(image):
        node.remove(old)
    for _, path, _, _ in entries:
        ET.SubElement(ET.SubElement(node, image), image_loc).text = BASE + path
    ET.register_namespace("", site_ns)
    ET.register_namespace("image", image_ns)
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
