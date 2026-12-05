"""Publish the collections index from the existing storefront layout."""

from html import escape, unescape
import json
from pathlib import Path
import re

from home_showcase import asset

COLLECTIONS = re.compile(r'<section class="panel" id="collections"[^>]*>.*?</section>', re.S)
NAV = re.compile(r'<nav class="nav"[^>]*>.*?</nav>', re.S)
HEADER = re.compile(r'<header class="top">.*?</header>', re.S)
SHARE_OPTIONS = re.compile(r'data-share-pages="([^"]*)"')
URL = "https://saad1910.com/collections/"
TITLE = "المجموعات | شركة سعد شيخ الحدادين"


def publish_collections(output):
    home = (output / "index.html").read_text()
    head, body = home.split("</head>", 1)
    section = COLLECTIONS.search(body)[0].replace(' data-nosnippet hidden', '')
    section = section.replace('href="#top-10"', 'href="/#top-10"')
    section = section.replace('<h2 data-screen-heading>المجموعات</h2>',
                              '<h1 data-screen-heading>المجموعات</h1>', 1)
    header = HEADER.search(body)[0]
    options = json.loads(unescape(SHARE_OPTIONS.search(header)[1]))
    share_options = {"collections": {"path": "/collections/", "title": TITLE, "label": "مشاركة المجموعات"}}
    share_options["home"] = options["home"]
    header = SHARE_OPTIONS.sub(
        f'data-share-pages="{escape(json.dumps(share_options, ensure_ascii=False), quote=True)}"',
        header,
        count=1,
    )
    header = header.replace('id="brand-since">', 'id="brand-since" hidden>')
    header = header.replace('aria-label="العودة للرئيسية" hidden>›</a>',
                            'aria-label="العودة للرئيسية">رجوع</a>')
    nav = NAV.search(body)[0].replace('href="#collections"', 'href="/collections/" aria-current="page"')

    # Load the same styles in the same order, with no storefront loading overlay.
    head = re.sub(r'<script\b(?![^>]*store-analytics)[^>]*>.*?</script>', '', head, flags=re.S)
    head = re.sub(r'<style>html\[data-store-(?:intro|loading)\].*?</style>', '', head, flags=re.S)
    head = re.sub(r' media="print" data-store-style><noscript>[^<]*<link[^>]*></noscript>', '>', head)
    head = re.sub(r'<link rel="preload"[^>]*>', '', head)
    head = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', head, count=1)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*',
                  r'\g<1>تصفّح مجموعات الأدوات الصحية في متجر شركة سعد شيخ الحدادين.', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:title|twitter:title)" content=")[^"]*', r'\g<1>' + TITLE, head)
    head = head.replace('href="https://saad1910.com/"', f'href="{URL}"')
    head = head.replace('property="og:url" content="https://saad1910.com/"', f'property="og:url" content="{URL}"')

    share_path, = re.findall(r'<script src="(/assets/storefront-share-[^"]+\.js)" defer>', body)
    share = (output / share_path.lstrip('/')).read_text().replace(
        'if (currentEdition?.ids.includes(current)',
        'if (typeof currentEdition !== "undefined" && currentEdition?.ids.includes(current)', 1)
    index_script = asset(output, "collections-index.js", (
        share + '\n' + Path(__file__).with_name("collections_index.js").read_text()
    ).encode())
    navigation = asset(output, "collections-return.js",
                       Path(__file__).with_name("collections_return.js").read_bytes())

    dialog, = re.findall(r'<dialog\b[^>]*data-share-dialog[^>]*>.*?</dialog>', body, re.S)
    header = header.replace('href="#home"', 'href="/#home"')
    nav = re.sub(r'href="#(home|favorites|cart)"', r'href="/#\1"', nav)
    page = (head + '</head>\n<body>\n<div class="app">' + header
            + '<main>' + section + '</main>' + nav + '</div>' + dialog
            + f'<script defer src="{index_script}"></script>\n</body>\n</html>\n')

    return_pages = {output / "index.html"}
    return_pages.update(output / href.strip("/") / "index.html"
                        for href in re.findall(r'href="(/[a-z-]+/)"', section))
    for file in output.rglob("index.html"):
        if file.relative_to(output).parts[0] == "admin":
            continue
        original = file.read_text()
        document = NAV.sub(lambda match: re.sub(r'href="/?#collections"', 'href="/collections/"', match[0]), original)
        document = re.sub(r'(<a\b[^>]*\bid="back"[^>]*\bhref=")/#collections"', r'\g<1>/collections/"', document)
        if file in return_pages:
            tag = f'<script defer src="{navigation}"></script>\n'
            if "</body>" in document:
                document = document.replace("</body>", tag + "</body>", 1)
            else:
                document += tag
        if document != original:
            file.write_text(document)

    # The Jacuzzi collection has its own address and shares the standard storefront dialog.
    jacuzzi = output / "jacuzzis-bathtubs" / "index.html"
    if jacuzzi.exists():
        jacuzzi_path = "/jacuzzis-bathtubs/"
        share_label = "مشاركة قسم الجاكوزي وأحواض الاستحمام"
        share_title = "جاكوزي وأحواض استحمام | شركة سعد شيخ الحدادين"
        button, = re.findall(r'<button\b[^>]*data-share-page\s[^>]*>.*?</button>', header, re.S)
        fixed_options = {"home": {"path": jacuzzi_path, "title": share_title, "label": share_label}}
        button = SHARE_OPTIONS.sub(
            f'data-share-pages="{escape(json.dumps(fixed_options, ensure_ascii=False), quote=True)}"',
            button,
            count=1,
        ).replace('مشاركة المتجر', share_label)
        css = re.search(r'<link rel="stylesheet" href="(/assets/storefront-share-[^"]+\.css)"', head)[1]
        js = asset(output, "jacuzzi-collection-share.js", share.encode())
        document = jacuzzi.read_text()
        document, changed = re.subn(
            r'<a\b[^>]*id="back"[^>]*>.*?</a>',
            lambda m: '<div class="share-actions">' + button + m[0] + '</div>',
            document,
            count=1,
        )
        if changed != 1:
            raise ValueError("Missing Jacuzzi collection back link")
        document = document.replace("</head>", f'<link rel="stylesheet" href="{css}">\n</head>', 1)
        dialog_markup = dialog.replace("مشاركة المتجر", share_label)
        document = document.replace("</body>", f'{dialog_markup}\n<script defer src="{js}"></script>\n</body>', 1)
        jacuzzi.write_text(document)

    destination = output / "collections" / "index.html"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(page)
    sitemap = output / "sitemap.xml"
    sitemap.write_text(sitemap.read_text().replace("</urlset>", f"<url><loc>{URL}</loc></url></urlset>", 1))
