"""Publish the December 15 homepage entry and move the clearance shortcut."""
from pathlib import Path
import re
from home_showcase import asset

ARROW = ('<svg class="saad-route-arrow" aria-hidden="true" focusable="false" width="23" height="23" '
         'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.25" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5m6-6-6 6 6 6"/></svg>')
PORTAL = '''<svg class="saad-gateway-art" viewBox="0 0 124 118" fill="none" aria-hidden="true" focusable="false">
  <path d="M17 107 52 88h38l22 21H12z" fill="#35261b"/>
  <path d="M20 97V19h80v78M25 97V23h70v74M30 97V27h60v70M35 97V31h50v66" stroke="#725338" stroke-width=".8"/>
  <path d="M40 95V35l18 9v43z" fill="#38271c" stroke="#9e744d"/>
  <path d="M80 95V35l-18 9v43z" fill="#2a2019" stroke="#805d43"/>
  <path d="M60 47v41" stroke="#e0b583" stroke-width="1.3"/><path d="M20 102h80" stroke="#9a734e" stroke-width=".8"/>
</svg>'''
TAG = ('<svg class="saad-clearance-tag" aria-hidden="true" focusable="false" viewBox="0 0 24 24" '
       'fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">'
       '<path d="M4.5 11 13 3.5h7.5v7.4l-8.6 8.6a1.4 1.4 0 0 1-2 0L4.5 14a2 2 0 0 1 0-3Z"/>'
       '<circle cx="16.7" cy="7.5" r="1.15"/></svg>')
INTRO = '''<section class="saad-digital-intro" aria-labelledby="saad-digital-intro-title">
  <h2 id="saad-digital-intro-title">معرض سعد بنسخته الرقمية</h2>
  <p>تصفّح قطع الحمّام والمطبخ، قارن الألوان والمقاسات، ورتّب طلبك من مكانك.</p>
  <small>شحن إلى جميع المحافظات السورية</small>
</section>'''
GATEWAY = ('<a class="saad-home-library saad-collections-gateway" href="/collections/" dir="rtl">'
           '<span class="saad-gateway-copy"><strong>تصفّح كل المجموعات</strong>'
           '<small><span>الحمّام</span><span>المطبخ</span><span>الإكسسوارات</span></small>' + ARROW
           + '</span>' + PORTAL + '</a>')
TOP = ('<a class="saad-top-bronze" href="/#top-10" aria-label="TOP 10، مختارات SAAD">'
       '<strong lang="en" dir="ltr">TOP 10</strong><span>مختارات <bdi lang="en" dir="ltr">SAAD</bdi></span>'
       + ARROW + '</a>')
CLEARANCE = ('<a class="saad-collections-clearance" id="clearance-preview" href="/clearance/" dir="rtl">'
             + TAG + '<strong>تصفية مختارات <bdi lang="en" dir="ltr">SAAD</bdi></strong>' + ARROW + '</a>')
OLD_TOP = re.compile(r'<a class="top-ten-entry"[^>]*>.*?</a>', re.S)
ASSISTANT_SHELF = re.compile(r'<div class="saad-home-discover">\s*(<a\b[^>]*data-saad-assistant-open[^>]*>.*?</a>)\s*<a class="saad-home-library"[^>]*>.*?</a>\s*</div>', re.S)
OLD_CLEARANCE = re.compile(r'<a class="saad-clearance-teaser" id="clearance-preview"[^>]*>.*?</a>', re.S)
KITCHEN_END = re.compile(r'(<a class="collection-wide collection-kitchen-extra" href="/kitchen-accessories/"[^>]*>.*?</a>)(\s*</div>\s*</section>\s*</main>)', re.S)
STORY = re.compile(r'<aside class="heritage-preview"[^>]*>.*?</aside>', re.S)
HOME = re.compile(r'(<section id="home">)(.*?)(?=<section class="panel" id="collections")', re.S)

def once(pattern, replacement, text):
    updated, count = pattern.subn(replacement, text)
    if count != 1:
        raise ValueError(f"Storefront preview anchor {pattern.pattern}: expected one, saw {count}")
    return updated

def publish_navigation_refresh(output):
    root, collections, sales = (output / p for p in ("index.html", "collections/index.html", "clearance/index.html"))
    html, groups, sale = [p.read_text(encoding="utf-8") for p in (root, collections, sales)]
    before = STORY.search(html)
    if not before or len(STORY.findall(html)) != 1:
        raise ValueError("Missing or repeated heritage panel")
    home_part, = HOME.finditer(html)
    original_home = home_part[0]
    new_home = once(OLD_TOP, "", original_home)
    new_home = once(OLD_CLEARANCE, "", new_home)
    new_home = once(ASSISTANT_SHELF,
                    lambda m: '<div class="saad-home-discover saad-discovery-refresh">' + INTRO + GATEWAY + m[1] + '</div>',
                    new_home)
    if new_home.count('<span>أحدث إصدارات <bdi lang="en" dir="ltr">JAVA MIX</bdi></span>') != 1:
        raise ValueError("Unexpected AURA caption or brand")
    home_doc = html[:home_part.start()] + new_home + html[home_part.end():]
    if STORY.search(home_doc)[0] != before[0]:
        raise ValueError("Refusing to modify the heritage panel")
    groups = once(OLD_TOP, lambda _: TOP, groups)
    groups = once(KITCHEN_END, lambda m: m[1] + '\n' + CLEARANCE + m[2], groups)

    # Keep direct shares useful. Actual same-tab navigation is still handled by store_back.js.
    back = re.compile(r'<a\b[^>]*\bid="back"[^>]*>')
    sale = once(back, lambda m: re.sub(r'\bhref="[^"]+"', 'href="/collections/#clearance-preview"', m[0], count=1), sale)

    legacy = asset(output, "saad-navigation-legacy.js", Path(__file__).with_suffix(".js").read_bytes())
    charset = '<meta charset="utf-8">'
    if home_doc.count(charset) != 1:
        raise ValueError("Unexpected homepage charset")
    home_doc = home_doc.replace(charset, charset + f'\n<script defer src="{legacy}"></script>', 1)
    style = asset(output, "saad-navigation-refresh.css", Path(__file__).with_suffix(".css").read_bytes())
    for path, doc in ((root, home_doc), (collections, groups)):
        if doc.count("</head>") != 1:
            raise ValueError(f"Unexpected document head: {path}")
        path.write_text(doc.replace("</head>", f'<link rel="stylesheet" href="{style}">\n</head>', 1), encoding="utf-8")
    sales.write_text(sale, encoding="utf-8")
