"""Install the selected DINOSAUR photos and a BRUSHED GOLD finish."""
from html import escape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from home_showcase import asset

SOURCE = Path(__file__).with_name("dinosaur-media")
BASE = "https://saad1910.com"
PRODUCT = "/dinosaur/"
FINISHES = {"BLACK": "أسود", "CHROME": "كروم", "BRUSHED GOLD": "BRUSHED GOLD"}
COVER_ALT = "خلاط مغسلة ديناصور بالأسود مع تدفّق الماء"
VIEWS = ("تدفّق الماء", "لقطة أمامية", "زاوية جانبية")
OLD = {"CHROME": "/assets/dinosaur-chrome.webp", "BLACK": "/assets/dinosaur-black-cover.webp"}
CARD = re.compile(r'<a\b[^>]*\bhref="(?:https://saad1910\.com)?/dinosaur/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section id="dinosaur"[^>]*>.*?</section>', re.S)
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
CATALOG = re.compile(r'("dinosaur": \{[^\n]*\n.*?)(\n  \},)', re.S)
OLD_IMG = re.compile(r'<img\b[^>]*(?:src|data-deferred-card-src)="/assets/dinosaur-(?:black-cover|chrome)\.webp"[^>]*>')


def photos(output, thumbs=False):
    for finish, name in FINISHES.items():
        slug = finish.lower().replace(" ", "-")
        for i, view in enumerate(VIEWS, 1):
            if i > 1 and not thumbs:
                break
            key = f"{slug}-{i:02}"
            def add(name):
                return asset(output, f"dinosaur-refresh-{name}.webp", (SOURCE / f"{name}.webp").read_bytes())
            alt = COVER_ALT if (finish, i) == ("BLACK", 1) else f"خلاط ديناصور · {name} · {view}"
            yield finish, add(key), add(key + "-thumb") if thumbs else None, alt


def dinosaur_catalog_images(main, output):
    images = {color: path for color, path, _, _ in photos(output)}

    def replace(m):
        entry = m[1]
        variants = re.search(r'images: (\{[^\n]+\})', entry)
        if not variants or json.loads(variants[1]) != OLD or 'defaultColor: "BLACK"' not in entry:
            raise ValueError("Unexpected DINOSAUR finish configuration")
        entry = entry[:variants.start(1)] + json.dumps(images) + entry[variants.end(1):]
        entry, searches = re.subn(r'(\bsearch: ")[^"]+', lambda match: match[0] + " brushed gold براش جولد", entry)
        if searches != 1:
            raise ValueError("Expected one DINOSAUR search label")
        return entry + m[2]

    main, count = CATALOG.subn(replace, main)
    if count != 1:
        raise ValueError("Expected one DINOSAUR catalog record")
    return main


def revised_img(tag, cover):
    tag = re.sub(r'\s+(?:srcset|sizes)="[^"]*"', '', tag)
    source = "data-deferred-card-src" if 'data-deferred-card-src=' in tag else "src"
    for attr, value in ((source, cover), ("alt", COVER_ALT), ("width", "790"), ("height", "988")):
        pattern = rf'(\s{attr}=)"[^"]*"'
        if re.search(pattern, tag):
            tag = re.sub(pattern, lambda m: f'{m[1]}"{value}"', tag, count=1)
        else:
            tag = tag[:-1] + f' {attr}="{value}">'
    return tag


def install_dinosaur_album(output):
    entries = list(photos(output, thumbs=True))
    cover = entries[0][1]
    target = output / "dinosaur/index.html"
    counts = {}

    def card(m):
        html, count = OLD_IMG.subn(lambda p: revised_img(p[0], cover), m[0], count=1)
        if count:
            counts[page.relative_to(output).as_posix()] = counts.get(page.relative_to(output).as_posix(), 0) + 1
            html = re.sub(r'<source\b[^>]*>', '', html)
        return html

    for page in output.rglob("index.html"):
        original = page.read_text(encoding="utf-8")
        revised = CARD.sub(card, original)
        if revised != original:
            page.write_text(revised, encoding="utf-8")
    if not all(name in counts for name in ("index.html", "mixers/index.html")):
        raise ValueError(f"Expected DINOSAUR cover on both storefront pages: {counts}")

    buttons = [
        f'<button type="button" data-gallery-color="{finish}" data-gallery-src="{path}" '
        f'data-width="790" data-height="988" aria-label="{escape(alt, quote=True)}" '
        f'aria-pressed="{str(path == cover).lower()}"{" hidden" if finish != "BLACK" else ""}>'
        f'<img src="{thumb}" width="200" height="250" alt="" loading="lazy" decoding="async"></button>'
        for finish, path, thumb, alt in entries
    ]
    gallery = '<div class="product-gallery" role="group" aria-label="صور المنتج">' + "".join(buttons) + "</div>"
    option = ('<button type="button" class="option" data-color="BRUSHED GOLD" '
              'data-photo-label="خلاط مغسلة ديناصور DINOSAUR · BRUSHED GOLD" '
              'aria-pressed="false" lang="en" dir="ltr">BRUSHED GOLD</button>')

    def panel(m):
        html, count = OLD_IMG.subn(lambda p: revised_img(p[0], cover), m[0], count=1)
        if count != 1 or 'class="product-gallery"' in html or html.count('<div class="product-info">') != 1:
            raise ValueError("Unexpected DINOSAUR gallery markup")
        html, count = re.subn(r'(<div class="options" aria-label="الألوان">.*?)(</div>)',
                              lambda m: m[1] + option + m[2], html, count=1, flags=re.S)
        if count != 1:
            raise ValueError("Expected a DINOSAUR finish picker")
        return html.replace('<div class="product-info">', '<div class="product-info">' + gallery, 1)

    doc, count = PANEL.subn(panel, target.read_text(encoding="utf-8"))
    if count != 1:
        raise ValueError("Expected one DINOSAUR product panel")
    doc, shared = re.subn(r'(<meta\b[^>]*(?:property="og:image"|name="twitter:image")[^>]*content=")[^"]+(")',
                          lambda m: m[1] + BASE + cover + m[2], doc)
    doc, labels = re.subn(r'(<meta\b[^>]*(?:property="og:image:alt"|name="twitter:image:alt")[^>]*content=")[^"]+(")',
                          lambda m: m[1] + escape(COVER_ALT, quote=True) + m[2], doc)

    def revise_schema(m):
        data = json.loads(m[2])
        if data.get("url") != BASE + PRODUCT:
            raise ValueError("Unexpected DINOSAUR schema identity")
        data["image"] = [BASE + path for _, path, _, _ in entries]
        return m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m[3]

    doc, count = SCHEMA.subn(revise_schema, doc)
    if (shared, labels, count) != (2, 2, 1):
        raise ValueError(f"Unexpected DINOSAUR image metadata {(shared, labels, count)}")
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
        raise ValueError("Duplicate DINOSAUR image-sitemap entries")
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
