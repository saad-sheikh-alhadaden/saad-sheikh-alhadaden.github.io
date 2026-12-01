"""Publish the JAVA MIX editions as crawlable storefront destinations."""
from html import escape
import re

from category_pages import BRAND, HEAD_SCHEMA, HOST, schema_tag
from java_editions import AURA_FINISHES, COLLECTION, NOVA_FINISHES, edition_url

GROUP = "/java-mix/"
GROUP_NAME = "أطقم خلاطات جافا ميكس JAVA MIX"
GROUP_TITLE = "أطقم خلاطات نحاس جافا ميكس JAVA MIX في دمشق | SAAD"
GROUP_DESCRIPTION = (
    "اكتشف أطقم خلاطات النحاس من جافا ميكس، العلامة الخاصة بشركة سعد شيخ الحدادين في دمشق. "
    "تصفّح أورا AURA وكيوب CUBE ونوفا NOVA، واختر خلاطات الحمام والمطبخ بالتشطيب الذي يناسبك."
)
# Each description appears on the page as well as in search and sharing metadata.
EDITION_COPY = {
    "aura": ("أورا", "تتميّز خلاطات أورا النحاسية بالقوس الانسيابي في خلاط المجلى وبالمقبض المفتوح. "
             "اكتشف قطع الحمام والمطبخ بستة تشطيبات، منها الأسود مع الروز غولد. "
             f"تبدأ أسعار القطعة من {min(price for _, price in AURA_FINISHES.values())} دولاراً."),
    "cube": ("كيوب", "تجمع كيوب بين الخطوط المستقيمة والمقابض الهندسية في خمسة خلاطات نحاسية للمغسلة "
             "والبانيو والتواليت والمجلى. اختر من ثمانية تشطيبات، منها الكروم والذهبي المصقول بالفرشاة."),
    "nova": ("نوفا", "مقابض بانحناءات ناعمة تجمع قطع نوفا الخمس للحمام والمطبخ. اختر خلاطك النحاسي "
             f"بالكروم ({NOVA_FINISHES['chrome'][1]} دولاراً للقطعة)، "
             f"أو الذهبي والروز غولد ({NOVA_FINISHES['gold'][1]} دولاراً)، "
             f"أو النيكل الأسود اللامع ({NOVA_FINISHES['polished-black-nickel'][1]} دولاراً)."),
}


def metadata(page, title, description, path, cover, image_alt, crumbs):
    url = HOST + path
    page = re.sub(r"<title>[^<]+</title>", f"<title>{escape(title)}</title>", page, count=1)
    page = re.sub(r'<link rel="canonical" href="[^"]+">', f'<link rel="canonical" href="{url}">', page, count=1)
    values = {
        "description": description, "og:description": description, "og:title": title, "og:type": "website",
        "og:url": url, "og:image": HOST + cover, "og:image:alt": image_alt, "og:image:type": "image/webp",
        "og:image:width": "790", "og:image:height": "988", "twitter:image": HOST + cover, "twitter:image:alt": image_alt,
    }
    def update_tag(match):
        if match[2] not in values:
            return match[0]
        return match[1] + escape(values[match[2]]) + '">'
    page = re.sub(r'(<meta (?:name|property)="([^"]+)" content=")[^"]*">', update_tag, page)
    collection = {
        "@type": "CollectionPage", "name": crumbs[-1][0], "url": url, "description": description,
        "inLanguage": "ar-SY", "image": HOST + cover,
        "publisher": {"@type": "Organization", "name": BRAND, "url": HOST + "/"},
    }
    if path == GROUP:
        collection["mainEntity"] = {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i, "url": HOST + edition_url(key), "name": f"{label} {key.upper()}"}
            for i, (key, (label, _)) in enumerate(EDITION_COPY.items(), 1)
        ]}
    else:
        collection["isPartOf"] = {"@type": "CollectionPage", "url": HOST + GROUP, "name": GROUP_NAME}
    breadcrumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": HOST + href}
        for i, (label, href) in enumerate(crumbs, 1)
    ]}
    page = HEAD_SCHEMA.sub("", page)
    return page.replace("</title>", "</title>\n" + schema_tag(collection) + "\n" + schema_tag(breadcrumbs), 1)


def install_java_search_pages(output, covers):
    index = output / "java-mix" / "index.html"
    template = index.read_text()
    crumbs = [("الرئيسية", "/"), (GROUP_NAME, GROUP)]
    index.write_text(metadata(template, GROUP_TITLE, GROUP_DESCRIPTION, GROUP, covers["aura"], "خلاط جافا ميكس أورا", crumbs))
    # Keep one shopping interface for direct visits, shared links and color galleries.
    def hide_selector(match):
        return match[0].replace('id="java-mix">', 'id="java-mix" data-nosnippet hidden>', 1).replace("<h1 ", "<h2 ", 1).replace("</h1>", "</h2>", 1)
    template = COLLECTION.sub(hide_selector, template, count=1)
    image_entries = {}
    for key, (label, description) in EDITION_COPY.items():
        path = edition_url(key)
        name = f"خلاطات {label} {key.upper()}"
        page = template.replace('data-screen="java-mix"', f'data-screen="java-mix" data-java-edition="{key}"', 1)
        panel_id = f"java-mix-{key}-edition"
        pattern = rf'<section class="panel" id="{panel_id}" data-nosnippet hidden>(.*?)</section>'
        panel = re.search(pattern, page, re.S)
        if not panel:
            raise ValueError(f"Missing JAVA MIX edition panel: {key}")
        body = re.sub(r'<h2 data-screen-heading>.*?</h2>(?:<p>.*?</p>)?', "", panel[1], count=1, flags=re.S)
        body = re.sub(r'<nav class="catalog-trail".*?</nav>', "", body, flags=re.S)
        breadcrumb = (f'<nav class="catalog-trail" aria-label="مسار التصفح"><a href="/">الرئيسية</a>'
                      f'<span aria-hidden="true">‹</span><a href="{GROUP}">أطقم خلاطات JAVA MIX</a>'
                      f'<span aria-hidden="true">‹</span><bdi aria-current="page">{label}</bdi></nav>')
        content = (f'<section class="panel" id="{panel_id}"><h1 data-screen-heading>خلاطات {label} '
                   f'<bdi lang="en" dir="ltr">{key.upper()}</bdi></h1><p class="catalog-intro">{escape(description)}</p>'
                   + body + breadcrumb + '</section>')
        page = page[:panel.start()] + content + page[panel.end():]
        title = f"{name} من جافا ميكس JAVA MIX | SAAD دمشق"
        page = metadata(page, title, description, path, covers[key], name, crumbs + [(name, path)])
        directory = index.parent / key
        directory.mkdir(exist_ok=True)
        (directory / "index.html").write_text(page)
        image_entries[path] = [covers[key], *re.findall(r'<img src="(/assets/[^"]+)"', body)]

    sitemap = output / "sitemap.xml"
    entries = "".join(f"<url><loc>{HOST}{path}</loc></url>" for path in image_entries)
    sitemap.write_text(sitemap.read_text().replace("</urlset>", entries + "</urlset>"))

    images = output / "product-images.xml"
    entries = []
    for path, sources in image_entries.items():
        urls = "".join(f"<image:image><image:loc>{HOST}{escape(src)}</image:loc></image:image>"
                       for src in dict.fromkeys(sources))
        entries.append(f"<url><loc>{HOST}{path}</loc>{urls}</url>")
    images.write_text(images.read_text().replace("</urlset>", "".join(entries) + "</urlset>"))
