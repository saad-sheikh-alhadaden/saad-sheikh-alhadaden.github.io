"""Give the storefront's bathroom collection screens permanent, shareable URLs."""

from html import escape
import json
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

HOST = "https://saad1910.com"
BRAND = "شركة سعد شيخ الحدادين"

# Screen ID (also its URL), followed by its title, shopping introduction and parent.
CATEGORIES = {
    "accessories": (
        "إكسسوارات وملحقات الحمام في دمشق",
        "لتجهيز الحمام، اختَر الملحقات للمرايا والشطافات ومصارف المياه، أو ادخل إلى الإكسسوارات لتنسيق حوامل المناشف والصابون وفرش الأسنان.",
        None,
    ),
    "bathroom-accessories": (
        "إكسسوارات حمام وأطقم إكسسوارات في دمشق",
        "نسّق حامل المناشف مع موزّع الصابون وكوب فرش الأسنان. اختر القطع منفردة أو تصفّح طقم الحمام من ست قطع، وقارن الألوان والأسعار في بطاقة كل موديل.",
        "accessories",
    ),
    "bathroom-fittings": (
        "ملحقات الحمام والشطافات ومصارف المياه في دمشق",
        "اختَر الشطاف والمحبس بحسب عدد مخارج المياه، وقارن بين مصرف الدش الخطي والمربّع. بتلاقي هون كمان مرايا الحمام وصبابات المغاسل وتجهيزات خزان الدفن.",
        "accessories",
    ),
    "bathroom-mirrors": (
        "مرايا حمام بإضاءة LED في دمشق",
        "قارن المرايا الدائرية والبيضاوية والمستطيلة والمقوّسة. بتلاقي قياس كل مرآة وسعرها مع صورتها حتى تختار الشكل والعرض المناسبين للمغسلة.",
        "bathroom-fittings",
    ),
    "toilets": (
        "كراسي تواليت أرضية ومعلّقة في دمشق",
        "إذا عندك خزان دفن، ابدأ من التواليتات المعلّقة. وللتركيب على الأرض، تصفّح الكراسي الأرضية. افتح الموديل لتقارن المقاس والشكل والسعر قبل الاختيار.",
        None,
    ),
    "stand-toilets": (
        "كراسي تواليت أرضية في دمشق",
        "قارن كراسي التواليت الأرضية حسب طول الكرسي وعرضه والمساحة المتاحة عندك. المجموعة بتضم موديلات بيضاء وملوّنة وتواليت ذكي، مع صور وسعر لكل موديل.",
        "toilets",
    ),
    "wall-toilets": (
        "كراسي تواليت معلّقة في دمشق",
        "إذا عم تختار تواليت دفن بخزان مخفي، قارن عمق الكرسي المعلّق مع المساحة قدّامه. شوف الأشكال الدائرية والمربّعة، ومقاس كل موديل ولونه وسعره.",
        "toilets",
    ),
}

HASH_LINK = re.compile(r'href="/?#(' + "|".join(CATEGORIES) + r')"')
SHARE = 'data-share-pages="{'
HEAD_SCHEMA = re.compile(r'<script type="application/ld\+json">.*?</script>', re.S)


def navigation_links(html, share_options):
    html = HASH_LINK.sub(lambda m: f'href="/{m[1]}/"', html)
    return html.replace(SHARE, SHARE + share_options, 1)


def schema_tag(value):
    return '<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", **value}, ensure_ascii=False
    ).replace("<", "\\u003c") + "</script>"


def category_page(template, screen):
    name, description, parent = CATEGORIES[screen]
    title = f"{name} | {BRAND}"
    url = f"{HOST}/{screen}/"
    head, body = template.split("</head>", 1)
    head = head.replace('<html lang="ar" dir="rtl">', f'<html lang="ar" dir="rtl" data-screen="{screen}">')
    head = head.replace('<meta charset="utf-8">', '<meta charset="utf-8"><base href="/">', 1)
    head = re.sub(r'<title>.*?</title>', f"<title>{escape(title)}</title>", head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]+', lambda m: m[1] + url, head)
    for tag, key, value in [('name', 'description', description), ('property', 'og:title', title),
                            ('property', 'og:description', description), ('property', 'og:url', url)]:
        head = re.sub(f'(<meta {tag}="{key}" content=")[^"]+', lambda m: m[1] + escape(value), head)

    body = body.replace('<section id="home">', '<section id="home" data-nosnippet hidden>', 1)
    body = re.sub(r'<h1([^>]*)>(.*?)</h1>', r'<h2\1>\2</h2>', body, count=1)
    panel = re.compile(r'(<section\b[^>]*\bid="' + screen + r'"[^>]*>)(.*?)</section>', re.S)
    match = panel.search(body)
    if not match or not match[1].endswith(" hidden>"):
        raise ValueError(f"Missing source panel for {screen}")
    opening = match[1].replace(" data-nosnippet", "").replace(" hidden>", ">")
    content, count = re.subn(r'<h2([^>]*data-screen-heading[^>]*)>(.*?)</h2>',
                             lambda m: f'<h1{m[1]}>{m[2]}</h1><p class="catalog-intro">{escape(description)}</p>',
                             match[2], count=1, flags=re.S)
    if count != 1:
        raise ValueError(f"Missing heading for {screen}")
    body = body[:match.start()] + opening + content + "</section>" + body[match.end():]
    parent_url = f"/{parent}/" if parent else "/#collections"
    body = body.replace('id="back" href="#home" aria-label="العودة للرئيسية" hidden',
                        f'id="back" href="{parent_url}" aria-label="العودة للقسم السابق"', 1)
    # The same cards supply the rendered list and its structured data.
    paths = dict.fromkeys(urlsplit(href).path for href in re.findall(r'<a\b[^>]*\bhref="(/[^"]*)"', content))
    items = [{"@type": "ListItem", "position": i, "url": HOST + path}
             for i, path in enumerate(paths, 1) if path.endswith("/")]
    if not items:
        raise ValueError(f"Empty category {screen}")
    collection = {"@type": "CollectionPage", "url": url, "name": name, "inLanguage": "ar-SY",
                  "description": description, "mainEntity": {"@type": "ItemList", "numberOfItems": len(items),
                                                              "itemListElement": items}}
    crumbs = []
    ancestor = screen
    while ancestor:
        label, _, parent_id = CATEGORIES[ancestor]
        crumbs.append((label, f"{HOST}/{ancestor}/"))
        ancestor = parent_id
    crumbs.append(("الرئيسية", HOST + "/"))
    breadcrumb = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": label, "item": link}
        for n, (label, link) in enumerate(reversed(crumbs), 1)]}
    return HEAD_SCHEMA.sub("", head) + schema_tag(collection) + schema_tag(breadcrumb) + "\n</head>" + body


# The original package already publishes these collections. Update the copy on its
# existing URL so the catalogue and its buying guides keep their separate purposes.
CATALOG_COPY = {
    "kitchen-mixers": (
        "قارن أسعار خلاطات المجلى الجدارية والشكّ وخلاطات السحب، وشوف الألوان المتاحة لكل موديل.",
        "اختَر خلاط المجلى بحسب مكان التمديدات: خلاط جداري أو خلاط يركب على الحوض. للمجالي الواسعة، قارن موديلات السحب مع الخلاطات العالية، وشوف سعر كل موديل وألوانه.",
    ),
    "washbasins": (
        "تصفّح مغاسل الحمّام مع خزائنها حسب العرض المتاح عندك، وقارن المقاسات والأسعار ضمن مجموعة Cabinet Luxury.",
        "قارن مغاسل البورسلان والغرانيت وأجران المغاسل حسب عرض المساحة وطريقة التركيب. وإذا بدك مساحة للتخزين، اختَر من المغاسل مع خزانة حسب القياس.",
    ),
    "encastre": (
        "تصفّح خلاطات الدفن وشاهد الموديلات والتشطيبات والأسعار.",
        "قارن أطقم خلاطات الدفن الكاملة أو اختَر خلاط دفن للمغسلة أو الشاور أو التواليت. افتح كل مجموعة لتشوف الموديلات والتشطيبات والأسعار.",
    ),
}


def build_category_pages(output):
    share_data = {key: {"path": f"/{key}/", "title": item[0], "label": "مشاركة المجموعة"}
                  for key, item in CATEGORIES.items()}
    share_options = escape(json.dumps(share_data, ensure_ascii=False)[1:-1], quote=True) + ","
    for page in output.rglob("index.html"):
        original = page.read_text()
        updated = navigation_links(original, share_options)
        slug = page.parent.name
        if slug in CATALOG_COPY:
            old, new = CATALOG_COPY[slug]
            if old not in updated:
                raise ValueError(f"Catalogue introduction changed for {slug}")
            updated = updated.replace(old, new)
            if slug == "encastre":
                title = "خلاطات دفن للحمام والشاور في دمشق"
                updated = updated.replace("خلاطات الدفن | " + BRAND, title + " | " + BRAND)
                updated = updated.replace("Encastre</bdi></h1></header>", "Encastre</bdi></h1></header>"
                                          + f'<p class="catalog-intro">{new}</p>', 1)
        if updated != original:
            page.write_text(updated)

    template = (output / "index.html").read_text()
    for screen in CATEGORIES:
        folder = output / screen
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(category_page(template, screen))

    sitemap = output / "sitemap.xml"
    xml = sitemap.read_text()
    locations = {loc.text for loc in ET.fromstring(xml).findall("{*}url/{*}loc")}
    entries = "".join(f"<url><loc>{HOST}/{screen}/</loc></url>" for screen in CATEGORIES
                      if f"{HOST}/{screen}/" not in locations)
    sitemap.write_text(xml.replace("</urlset>", entries + "</urlset>"))
