"""Add search metadata to existing canonical pages without changing their UI."""

import json
import re
from html import escape, unescape
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from category_pages import HOST, schema_tag

SCHEMA = re.compile(r'<script\b[^>]*\btype="application/ld\+json"[^>]*>(.*?)</script>', re.S)
CANONICAL = re.compile(r'<link rel="canonical" href="([^"]+)">')
TITLE = re.compile(r"<title>(.*?)</title>", re.S)
DESCRIPTION = re.compile(r'<meta name="description" content="([^"]*)">')
PRODUCT_CATEGORY = re.compile(r'<p class="category">\s*<a\b[^>]*\bhref="([^"]+)"[^>]*>(.*?)</a>\s*</p>', re.S)
HREF = re.compile(r'<a\b[^>]*\bhref="([^"]+)"', re.S)
MAIN = re.compile(r'<main(?:\s[^>]*)?>(.*?)</main>', re.S)
PUBLIC_COLLECTIONS = {
    "/collections/": {"Product", "ProductGroup", "CollectionPage"},
    "/jacuzzis-bathtubs/": {"Product", "ProductGroup"},
}
COLLECTIONS_URL = HOST + "/collections/"
COLLECTION_URLS = frozenset(HOST + route for route in PUBLIC_COLLECTIONS)


# Match how buyers describe these exact products in Syria without changing titles.
BUYER_DESCRIPTIONS = {
    "/ottoman-hammam-basin/": (
        "جرن حمام عثماني دائري من مجموعة آنتيك بمتجر سعد في دمشق. قطر 35 سم وارتفاع 25 سم، بستة ألوان مع صور لكل لون."
    ),
    "/industrial-stainless-steel-sink-60x45/": (
        "مجلى مطبخ صناعي ستانلس ستيل 60 × 45 سم، بحوض واحد مستطيل. اختار بين ستانلس 201 و304 وشوف الألوان والأسعار بمتجر سعد بدمشق."
    ),
    "/industrial-stainless-steel-sink-70x50/": (
        "مجلى مطبخ صناعي 70 × 50 سم بحوض واحد، من ستانلس ستيل 201 أو 304. بيجي مع صبّاب التصريف وتوصيلات الصرف. شوف الخيارات بمتجر سعد."
    ),
    "/industrial-stainless-steel-sink-80x50/": (
        "مجلى مطبخ صناعي ستانلس ستيل 80 × 50 سم بحوض واحد مستطيل. قارن درجتَي 201 و304 والألوان بمتجر سعد بدمشق."
    ),
    "/piano-five-function-304/": (
        "مجلى مطبخ بيانو 80 × 50 سم من ستانلس ستيل 304، بخمسة مفاتيح وشلّالين. "
        "قارن سعر الألوان وصورها بمتجر سعد بدمشق."
    ),
    "/smart-seven-key-sink-304/": (
        "مجلى مطبخ سمارت 80 × 50 سم من ستانلس ستيل 304. سبعة مفاتيح، "
        "شلّالين متحرّكين وشاشة حرارة. شوف الأسعار والألوان بمتجر سعد بدمشق."
    ),
    "/grohe-cistern/": (
        "خزان دفن غروهي GROHE ألماني للتواليت المعلّق من متجر سعد بدمشق. "
        "قارن سعر القواعد والشاسيه، مع كبسة الدفن أو بدونها."
    ),
    "/shower-ferrari/": (
        "شاور فيراري الذكي Shower Ferrari من متجر سعد بدمشق. "
        "شاشة حرارة، رش مطري ونفاثات للجسم. شوف السعر وصور الرمادي والذهبي المفرّش."
    ),
    "/rectangular-shower-cabin-back-jets/": (
        "بكادوش حمام مستطيل 120 × 80 سم من متجر سعد بدمشق. "
        "غرفة شاور بزجاج شفاف وإطار أبيض، مع دش يدوي ونفاثات لمساج الظهر."
    ),
    "/square-shower-cabin-back-jets/": (
        "بكادوش حمام مربّع 90 × 90 أو 100 × 100 سم من متجر سعد بدمشق. "
        "غرفة شاور بإطار أبيض، مع دش علوي ويدوي ونفاثات لمساج الظهر."
    ),
}


def update_buyer_description(route, document):
    description = BUYER_DESCRIPTIONS.get(route)
    if not description:
        return document
    links = list(CANONICAL.finditer(document))
    head = document[:links[0].end()] if links else ""
    if len(links) != 1 or links[0][1] != HOST + route or len(DESCRIPTION.findall(head)) != 1:
        raise ValueError(f"Missing or ambiguous search description at {route}")
    head = DESCRIPTION.sub(lambda _: f'<meta name="description" content="{escape(description, quote=True)}">',
                           head, count=1)
    return head + document[links[0].end():]


def _text(markup):
    return " ".join(unescape(re.sub(r"<[^>]*>", "", markup)).split())


def _canonical_link(href):
    parsed = urlsplit(unescape(href))
    return HOST + parsed.path if parsed.path.startswith("/") and not parsed.netloc else None


def _breadcrumb(links):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": position, "name": label, "item": url}
            for position, (label, url) in enumerate(links, 1)
        ],
    }


def install_search_metadata(output):
    """Use only canonical pages and category links already shown to shoppers."""
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    urls = list(dict.fromkeys(node.text for node in ET.parse(output / "sitemap.xml").iter(ns + "loc")))
    pages = {}
    types = {}
    for url in urls:
        route = urlsplit(url).path
        if not url.startswith(HOST + "/") or not route.endswith("/"):
            continue
        page = output / route.strip("/") / "index.html"
        if not page.is_file():
            continue
        document = page.read_text(encoding="utf-8")
        canonical = CANONICAL.search(document)
        if not canonical or canonical[1] != url:
            continue
        schemas = [json.loads(raw) for raw in SCHEMA.findall(document)]
        pages[url] = page, document[:canonical.end()], document[canonical.end():], schemas
        types[url] = {node.get("@type") for node in schemas}

    counts = {"product_trails": 0, "collections": 0}
    for url, (page, head, body, schemas) in pages.items():
        page_types = types[url]
        new = []
        product = next((node for node in schemas if node.get("@type") in {"Product", "ProductGroup"}), None)
        if product and product.get("name") and "BreadcrumbList" not in page_types:
            # This link is from the product detail, not from shared site navigation.
            for href, label in PRODUCT_CATEGORY.findall(body):
                category_url = _canonical_link(href)
                category = _text(label)
                if (category and category_url not in {url, HOST + "/"}
                        and ("CollectionPage" in types.get(category_url, set())
                             or category_url in COLLECTION_URLS)):
                    new.append(_breadcrumb([
                        ("الرئيسية", HOST + "/"), (category, category_url), (product["name"], url),
                    ]))
                    counts["product_trails"] += 1
                    break

        include = PUBLIC_COLLECTIONS.get(urlsplit(url).path)
        if include and "CollectionPage" not in page_types:
            main = MAIN.search(body)
            title = TITLE.search(head + body)
            description = DESCRIPTION.search(head + body)
            if not (main and title and description):
                raise ValueError(f"Missing collection content at {url}")
            label = _text(title[1].split(" | ", 1)[0])
            linked = list(dict.fromkeys(_canonical_link(href) for href in HREF.findall(main[1])))
            linked = [link for link in linked if link != url and (types.get(link, set()) & include
                      or (url == COLLECTIONS_URL and link in COLLECTION_URLS and link in pages))]
            if not linked:
                raise ValueError(f"No verified catalogue links at {url}")
            new.append({
                "@type": "CollectionPage", "@id": url + "#collection", "url": url,
                "name": label, "description": _text(description[1]), "inLanguage": "ar-SY",
                "mainEntity": {"@type": "ItemList", "numberOfItems": len(linked), "itemListElement": [
                    {"@type": "ListItem", "position": pos, "url": link}
                    for pos, link in enumerate(linked, 1)
                ]},
            })
            if "BreadcrumbList" not in page_types:
                trail = [("الرئيسية", HOST + "/")]
                if url != COLLECTIONS_URL:
                    trail.append(("المجموعات", COLLECTIONS_URL))
                new.append(_breadcrumb(trail + [(label, url)]))
            counts["collections"] += 1

        if new:
            metadata = "".join(schema_tag(node).replace("<script ",
                '<script data-saad-search-metadata ', 1) + "\n" for node in new)
            head += "\n" + metadata.rstrip("\n")
        document = head + body
        updated = update_buyer_description(urlsplit(url).path, document)
        if new or updated != document:
            page.write_text(updated, encoding="utf-8")
    print(f"Added search metadata: {counts['product_trails']} product trails, {counts['collections']} collections.")
