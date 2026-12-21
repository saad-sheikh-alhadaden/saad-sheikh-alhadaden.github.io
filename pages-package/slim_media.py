"""Publish Slim's editorial cover and four actual product photos separately."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from card_only_cover import set_attrs
from home_showcase import asset

SOURCE = Path(__file__).with_name("slim-media")
BASE = "https://saad1910.com"
PRODUCT = "/slim/"
CARD = re.compile(r'<a\b[^>]*\bhref="(?:https://saad1910\.com)?/slim/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section id="slim"[^>]*>.*?</section>', re.S)
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
OLD = {name: f"/assets/slim-{name}.webp" for name in ("cover", "profile", "overhead", "detail", "flow")}


def install_slim_photos(output):
    def publish(name):
        filename = f"slim-refresh-{name}.webp"
        return asset(output, filename, (SOURCE / filename).read_bytes())

    cover = publish("cover")
    entries = [publish(f"white-{n:02}") for n in range(1, 5)]
    full = entries[0]
    dims = {"width": 790, "height": 988}
    paths = dict(zip([OLD[k] for k in ("profile", "overhead", "detail", "flow")], entries))
    labels = dict(zip(entries, ("خلاط Slim الأبيض من الجانب", "خلاط Slim الأبيض بجانب المغسلة مع تدفّق المياه",
                                "لقطة مقرّبة لفوّهة خلاط Slim", "لقطة علوية لخلاط Slim الأبيض")))
    cover_tag = re.compile(r'<img\b[^>]*\b(?:src|data-deferred-card-src)="/assets/slim-cover\.webp"[^>]*>')
    hero_tag = re.compile(r'(<div class="product-image"[^>]*>\s*)(<img\b[^>]*\bsrc="/assets/slim-(?:cover|profile)\.webp"[^>]*>)')
    card_pages = set()

    def update_card(m):
        def update_image(image):
            source = "data-deferred-card-src" if "data-deferred-card-src=" in image[0] else "src"
            return set_attrs(image[0], {source: cover, **dims}, ("srcset", "sizes"))

        updated, count = cover_tag.subn(update_image, m[0])
        if count:
            if count != 1:
                raise ValueError("Unexpected Slim card image count")
            card_pages.add(page.relative_to(output).as_posix())
            updated = re.sub(r'<source\b[^>]*>', '', updated)
        return updated

    for page in output.rglob("index.html"):
        original = page.read_text(encoding="utf-8")
        revised = CARD.sub(update_card, original)
        if revised != original:
            page.write_text(revised, encoding="utf-8")
    if not {"index.html", "mixers/index.html"} <= card_pages:
        raise ValueError(f"Slim cards missing from storefront: {card_pages}")

    def update_panel(panel):
        html, count = hero_tag.subn(
            lambda m: m[1] + set_attrs(m[2], {"src": full, "alt": labels[full], **dims}, ("srcset", "sizes")),
            panel[0], count=1)
        if count != 1:
            raise ValueError("Expected an Slim hero")
        html, count = re.subn(r'<button\b[^>]*\bdata-gallery-src="/assets/slim-cover\.webp"[^>]*>.*?</button>', '', html, flags=re.S)
        if count > 1:
            raise ValueError("Unexpected Slim cover thumbnail count")

        def update_thumb(m):
            tag, old, content = m[1], m[2], m[3]
            new = paths[old]
            thumb = re.sub(r'<img\b[^>]*>', lambda i: set_attrs(i[0], {"src": new, "alt": labels[new]}, ("srcset", "sizes")),
                           content, count=1)
            return set_attrs(tag, {"data-gallery-src": new, "data-width": 790, "data-height": 988,
                                   "aria-label": labels[new], "aria-pressed": str(new == full).lower()}) + thumb

        html, count = re.subn(r'(<button\b[^>]*\bdata-gallery-src="(/assets/slim-(?:profile|overhead|detail|flow)\.webp)"[^>]*>)(.*?</button>)',
                              update_thumb, html, flags=re.S)
        if count != 4 or any(path in html for path in OLD.values()):
            raise ValueError("Unexpected Slim gallery photos")
        return html

    target = output / "slim/index.html"
    doc, count = PANEL.subn(update_panel, target.read_text(encoding="utf-8"))
    if count != 1:
        raise ValueError("Expected one Slim panel")
    doc, shared = re.subn(r'(<meta\b[^>]*(?:property="og:image"|name="twitter:image")[^>]*content=")https://saad1910\.com/assets/slim-cover\.webp(")',
                          lambda m: m[1] + BASE + cover + m[2], doc)

    def revise_schema(m):
        data = json.loads(m[2])
        if data.get("url") != BASE + PRODUCT:
            raise ValueError("Unexpected Slim schema identity")
        data["image"] = [BASE + path for path in entries]
        return m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m[3]

    doc, count = SCHEMA.subn(revise_schema, doc)
    if (shared, count) != (2, 1):
        raise ValueError(f"Unexpected Slim image metadata {(shared, count)}")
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
        raise ValueError("Duplicate Slim sitemap listing")
    if nodes:
        node = nodes[0]
    else:
        node = ET.SubElement(root, f"{{{site_ns}}}url")
        ET.SubElement(node, loc).text = BASE + PRODUCT
    for old in node.findall(image):
        node.remove(old)
    for path in entries:
        ET.SubElement(ET.SubElement(node, image), image_loc).text = BASE + path
    ET.register_namespace("", site_ns)
    ET.register_namespace("image", image_ns)
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)

