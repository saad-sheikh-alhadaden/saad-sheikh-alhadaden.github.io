from pathlib import Path
"""Publish the existing heritage story at a shareable standalone URL."""
from html import escape, unescape
import json
import re

from home_showcase import asset

PATH = "/story/"
URL = "https://saad1910.com" + PATH
TITLE = "قصّة SAAD | شركة سعد شيخ الحدادين"
DESCRIPTION = "حكاية إرثٍ دمشقي بدأت عام 1910. تعرّف على قصّة SAAD والأجيال التي حملت هذا الإرث."
LABEL = "مشاركة قصّة SAAD"
CONFIG = {"path": PATH, "title": TITLE, "label": LABEL}
SHARE = re.compile(r'data-share-pages="([^"]*)"')
HEADER = re.compile(r'<header class="top"[^>]*>.*?</header>', re.S)
STORY = re.compile(r'<section\b[^>]*\bid="heritage"[^>]*>')
SECTION = re.compile(r'<(/?)section\b[^>]*>')
NAV = re.compile(r'<nav class="nav"[^>]*>.*?</nav>', re.S)
CART_COUNT = """(() => {
  const count = document.getElementById('cart-count');
  if (!count) return;
  const refresh = () => {
    try {
      const items = JSON.parse(localStorage.getItem('saad-cobra-cart') || '[]');
      count.textContent = String(Array.isArray(items) ? items.reduce((total, item) =>
        Number.isSafeInteger(item?.qty) && item.qty > 0 ? total + item.qty : total, 0) : 0);
    } catch { count.textContent = '0'; }
  };
  window.addEventListener('pageshow', refresh);
  window.addEventListener('storage', refresh);
  refresh();
})();"""


def share_config(options):
    return 'data-share-pages="' + escape(json.dumps(options, ensure_ascii=False), quote=True) + '"'


def extract_story(body):
    opening = STORY.search(body)
    if not opening:
        raise ValueError("Missing heritage story")
    depth = 1
    for tag in SECTION.finditer(body, opening.end()):
        depth += -1 if tag[1] else 1
        if not depth:
            content = opening[0].replace(' data-nosnippet', '').replace(' hidden', '') + body[opening.end():tag.end()]
            heading = '<h2 data-screen-heading>قصّة <bdi>SAAD</bdi></h2>'
            if heading not in content or 'id="saad-generations-title"' not in content:
                raise ValueError("Incomplete heritage story")
            return content.replace(heading, heading.replace("h2", "h1"), 1)
    raise ValueError("Unclosed heritage story")


def install_heritage_page(output):
    homepage = output / "index.html"
    source = homepage.read_text()
    preview_link = '<a href="#heritage">قصّة SAAD</a>'
    if source.count(preview_link) != 1:
        raise ValueError("Missing or repeated story preview link")
    source = source.replace(preview_link, '<a href="/story/">قصّة SAAD</a>', 1)
    source = source.replace('a[href="#heritage"]', 'a[href="/story/"]')
    milano = Path(__file__).with_name("heritage-assets")
    cert_name = "milano-agency-display.webp"
    cert = asset(output, cert_name, (milano / cert_name).read_bytes())
    milano_css = (milano / "milano-partnership.css").read_text().replace("@CERT@", cert)
    milano_css_path = asset(output, "heritage-milano.css", milano_css.encode())
    milano_markup = (milano / "milano-partnership.html").read_text()
    anchor = '<figure class="heritage-executive-portrait">'
    if source.count(anchor) != 1:
        raise ValueError("Missing or repeated heritage partnership anchor")
    source = source.replace(anchor, milano_markup + "\n" + anchor, 1)
    source = source.replace("</head>", f'<link rel="stylesheet" href="{milano_css_path}">\n</head>', 1)
    head, body = source.split("</head>", 1)
    header = HEADER.search(body)[0]
    options = json.loads(unescape(SHARE.search(header)[1]))
    options["heritage"] = CONFIG
    updated_header = SHARE.sub(lambda _: share_config(options), header, count=1)

    story_header = SHARE.sub(lambda _: share_config({"home": CONFIG, "heritage": CONFIG}), header, count=1)
    story_header = story_header.replace('href="#home"', 'href="/"')
    story_header = story_header.replace('id="brand-since">', 'id="brand-since" hidden>')
    story_header = story_header.replace('aria-label="العودة للرئيسية" hidden>›</a>',
                                       'aria-label="العودة للرئيسية">رجوع</a>')
    story_header = story_header.replace("مشاركة المتجر", LABEL)
    nav = re.sub(r'href="#(home|favorites|cart)"', r'href="/#\1"', NAV.search(body)[0])
    story = extract_story(body)
    viewer, = re.findall(r'<dialog\b[^>]*id="heritage-photo-viewer"[^>]*>.*?</dialog>', body, re.S)
    dialog, = re.findall(r'<dialog\b[^>]*data-share-dialog[^>]*>.*?</dialog>', body, re.S)
    style, = (tag for tag in re.findall(r'<style(?:\s[^>]*)?>.*?</style>', body, re.S)
              if "#heritage .heritage-generations-grid" in tag)
    feature, = re.findall(r'<script[^>]+src="(/assets/saad-showcase-[a-f0-9]+\.js)"[^>]*>', body)
    back_script = asset(output, "store-back.js", Path(__file__).with_name("store_back.js").read_bytes())
    share_path, = re.findall(r'<script[^>]+src="(/assets/storefront-share-[a-f0-9]+\.js)"[^>]*>', body)
    share = (output / share_path.lstrip("/")).read_text()
    guard = "if (currentEdition?.ids.includes(current)"
    assert share.count(guard) == 1
    share = share.replace(guard, 'if (typeof currentEdition !== "undefined" && currentEdition?.ids.includes(current)', 1)
    share_script = asset(output, "heritage-page.js", (share + "\n" + CART_COUNT).encode())
    holiday, = sorted((output / "assets").glob("holiday-offer-*.js"))

    head = re.sub(r'<script\b(?![^>]*(?:store-analytics|media-protection))[^>]*>.*?</script>', '', head, flags=re.S)
    head = re.sub(r'<style>html\[data-store-(?:intro|loading)\].*?</style>', '', head, flags=re.S)
    head = re.sub(r' media="print" data-store-style(?: data-store-nonblocking)?><noscript>\s*<link[^>]*>\s*</noscript>', '>', head)
    head = re.sub(r'<link rel="preload"[^>]*>', '', head)
    head = re.sub(r'<title>.*?</title>', lambda _: f'<title>{TITLE}</title>', head, count=1)
    for fields, value in ((r'og:title|twitter:title', TITLE),
                          (r'description|og:description|twitter:description', DESCRIPTION),
                          (r'og:url', URL)):
        head = re.sub(rf'(<meta (?:name|property)="(?:{fields})" content=")[^"]*', lambda m: m[1]+value, head)
    head, n = re.subn(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', head)
    if n != 1:
        raise ValueError("Missing homepage canonical")
    styling = """<style>#heritage .heritage-story h1{margin:0;color:#e4c59a;font-size:19px;line-height:1.35;font-weight:700}
[data-screen="heritage"] .brand-since[hidden]{display:none}
</style>"""
    # Keep the existing story markup, header, navigation, and image viewer in sync with the store.
    document = (head.replace('<html lang="ar" dir="rtl">', '<html lang="ar" dir="rtl" data-screen="heritage">', 1)
                + style + styling + '</head>\n<body>\n<div class="app">' + story_header
                + '<main>' + story + '</main>' + nav + '</div>' + viewer + dialog
                + f'<script defer src="{feature}"></script><script defer src="{share_script}"></script>'
                + f'<script defer src="/assets/{holiday.name}"></script><script defer src="{back_script}"></script>\n</body>\n</html>\n')
    destination = output / PATH.strip("/") / "index.html"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(document)
    homepage.write_text(source.replace(header, updated_header, 1))
