"""Merge verified product and variant images into the existing image sitemap."""
import json
import re
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit
from xml.etree import ElementTree as ET

BASE = "https://saad1910.com"
SITEMAP = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE = "http://www.google.com/schemas/sitemap-image/1.1"
LD = re.compile(r'<script\b[^>]*\btype=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)
CANONICAL = re.compile(r'<link\b[^>]*\brel="canonical"[^>]*\bhref="([^"]+)"', re.I)

def nodes(value):
    if isinstance(value, dict):
        yield value
        yield from nodes(value.get("@graph"))
    elif isinstance(value, list):
        for item in value:
            yield from nodes(item)

def product_records(record, canonical, *, variant=False):
    types = record.get("@type", [])
    types = (types,) if isinstance(types, str) else types if isinstance(types, list) else ()
    url = record.get("url")
    if url:
        if not isinstance(url, str):
            return
        parsed = urlsplit(urljoin(BASE, url))
        expected = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))
        if expected != canonical or (not variant and (parsed.query or parsed.fragment)):
            return
    if "Product" in types or "ProductGroup" in types:
        yield record
    if "ProductGroup" in types:
        for child in nodes(record.get("hasVariant")):
            yield from product_records(child, canonical, variant=True)


def product_images(head, canonical, output):
    seen = set()
    for match in LD.finditer(head):
        try:
            records = json.loads(match[1])
        except json.JSONDecodeError:
            continue
        for top in nodes(records):
            for record in product_records(top, canonical):
                images = record.get("image", [])
                for image in images if isinstance(images, list) else [images]:
                    if isinstance(image, dict):
                        image = image.get("contentUrl") or image.get("url")
                    if not isinstance(image, str) or not image:
                        continue
                    asset = urljoin(BASE, image)
                    parsed = urlsplit(asset)
                    path = unquote(parsed.path)
                    if (f"{parsed.scheme}://{parsed.netloc}" != BASE or not path.startswith("/assets/")
                            or ".." in path.split("/") or parsed.query or parsed.fragment
                            or not (output / path.lstrip("/")).is_file() or asset in seen):
                        continue
                    seen.add(asset)
                    yield asset

def complete_image_sitemap(output, write_to=None):
    target = output / "product-images.xml"
    urls = ET.parse(output / "sitemap.xml").getroot()
    images = ET.parse(target)
    root = images.getroot()
    tag = lambda space, local: f"{{{space}}}{local}"
    loc = tag(SITEMAP, "loc")
    page_nodes = {}
    known = {}
    image_loc = tag(IMAGE, "loc")
    for element in root:
        canonical = element.findtext(loc)
        if canonical:
            page_nodes.setdefault(canonical, element)
            known.setdefault(canonical, set()).update(
                image.findtext(image_loc) for image in element.findall(tag(IMAGE, "image"))
            )
    visited = set()
    added_pages = added_images = 0

    for entry in urls:
        canonical = entry.findtext(loc)
        if not canonical or canonical in visited:
            continue
        visited.add(canonical)
        parsed = urlsplit(canonical)
        path = unquote(parsed.path)
        if (f"{parsed.scheme}://{parsed.netloc}" != BASE or ".." in path.split("/")
                or not path.endswith("/") or parsed.query or parsed.fragment):
            continue
        html = output / path.lstrip("/") / "index.html"
        if not html.is_file():
            continue
        head = html.read_text(encoding="utf-8").split("</head>", 1)[0]
        if CANONICAL.findall(head) != [canonical]:
            continue
        sources = [asset for asset in product_images(head, canonical, output)
                   if asset not in known.get(canonical, ())]
        if not sources:
            continue
        node = page_nodes.get(canonical)
        if node is None:
            node = ET.SubElement(root, tag(SITEMAP, "url"))
            ET.SubElement(node, loc).text = canonical
            added_pages += 1
        for image in sources:
            photo = ET.SubElement(node, tag(IMAGE, "image"))
            ET.SubElement(photo, tag(IMAGE, "loc")).text = image
        added_images += len(sources)
    if added_images:
        ET.register_namespace("", SITEMAP)
        ET.register_namespace("image", IMAGE)
        images.write(write_to or target, encoding="utf-8", xml_declaration=True)
    return added_pages, added_images
