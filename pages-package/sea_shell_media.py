"""Replace the SEA SHELL gallery and preserve the selected editorial cover."""
from html import escape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from home_showcase import asset

SOURCE = Path(__file__).with_name("sea-shell-media")
BASE = "https://saad1910.com"
PRODUCT = "/sea-shell/"
FINISHES = {"BLACK": "أسود", "GRAY": "رمادي", "WHITE": "أبيض"}
SLUG = {"BLACK": "black-01", "GRAY": "gray", "WHITE": "white-01"}
OLD = {color: f"/assets/sea-shell-{color.lower()}.webp" for color in FINISHES}
COVER_ALT = "غلاف خلاط مغسلة صدفة البحر SEA SHELL"
CARD = re.compile(r'<a\b[^>]*\bhref="(?:https://saad1910\.com)?/sea-shell/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section id="sea-shell"[^>]*>.*?</section>', re.S)
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
CATALOG = re.compile(r'("sea-shell": \{[^\n]*\n.*?)(\n  \},)', re.S)
OLD_IMG = re.compile(r'<img\b[^>]*(?:src|data-deferred-card-src)="/assets/sea-shell-(?:cover|white|gray|black)\.webp"[^>]*>')


def publish(output, name):
    return asset(output, f"sea-shell-refresh-{name}.webp", (SOURCE / f"sea-shell-refresh-{name}.webp").read_bytes())


def photos(output):
    for finish, name in FINISHES.items():
        yield finish, publish(output, SLUG[finish]), f"خلاط مغسلة صدفة البحر SEA SHELL · {name}"


def sea_shell_catalog_images(main, output):
    images = {color: path for color, path, _ in photos(output)}

    def replace(m):
        entry = m[1]
        variants = re.search(r'images: (\{[^\n]+\})', entry)
        if not variants or json.loads(variants[1]) != OLD or 'defaultColor: "BLACK"' not in entry:
            raise ValueError("Unexpected SEA SHELL finish configuration")
        entry = entry[:variants.start(1)] + json.dumps(images) + entry[variants.end(1):]
        return entry + m[2]

    main, count = CATALOG.subn(replace, main)
    if count != 1:
        raise ValueError("Expected one SEA SHELL catalog record")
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


def install_sea_shell_photos(output):
    entries = list(photos(output))
    cover = publish(output, "cover")
    hero = entries[0][1]
    target = output / "sea-shell/index.html"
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
        raise ValueError(f"Expected SEA SHELL cover on both storefront pages: {counts}")

    def panel(m):
        html, count = OLD_IMG.subn(lambda p: revised_img(p[0], hero).replace(COVER_ALT, escape(entries[0][2], quote=True)), m[0], count=1)
        if count != 1 or 'class="product-gallery"' in html or html.count('<div class="product-info">') != 1:
            raise ValueError("Unexpected SEA SHELL gallery markup")
        return html

    doc, count = PANEL.subn(panel, target.read_text(encoding="utf-8"))
    if count != 1:
        raise ValueError("Expected one SEA SHELL product panel")
    doc, shared = re.subn(r'(<meta\b[^>]*(?:property="og:image"|name="twitter:image")[^>]*content=")[^"]+(")',
                          lambda m: m[1] + BASE + cover + m[2], doc)
    doc, labels = re.subn(r'(<meta\b[^>]*(?:property="og:image:alt"|name="twitter:image:alt")[^>]*content=")[^"]+(")',
                          lambda m: m[1] + escape(COVER_ALT, quote=True) + m[2], doc)

    def revise_schema(m):
        data = json.loads(m[2])
        if data.get("url") != BASE + PRODUCT:
            raise ValueError("Unexpected SEA SHELL schema identity")
        data["image"] = [BASE + path for _, path, _ in entries]
        return m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m[3]

    doc, count = SCHEMA.subn(revise_schema, doc)
    if (shared, labels, count) != (2, 2, 1):
        raise ValueError(f"Unexpected SEA SHELL image metadata {(shared, labels, count)}")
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
        raise ValueError("Duplicate SEA SHELL image-sitemap entries")
    if nodes:
        node = nodes[0]
    else:
        node = ET.SubElement(root, f"{{{site_ns}}}url")
        ET.SubElement(node, loc).text = BASE + PRODUCT
    for old in node.findall(image):
        node.remove(old)
    for _, path, _ in entries:
        ET.SubElement(ET.SubElement(node, image), image_loc).text = BASE + path
    ET.register_namespace("", site_ns)
    ET.register_namespace("image", image_ns)
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)



