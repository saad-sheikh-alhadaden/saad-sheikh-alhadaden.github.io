"""Publish the branch directory with its own small navigation controller."""
from hashlib import sha256
from html import escape, unescape
import json
from pathlib import Path
import re

CONTACT = re.compile(r'<section class="panel" id="contact">.*?</section>', re.S)
SHARE_OPTIONS = re.compile(r'data-share-pages="([^"]*)"')
SHARE_SCRIPT = re.compile(r'<script src="(/assets/storefront-share-[^"]+\.js)" defer></script>')
CATALOG_SCRIPTS = re.compile(
    r'<script[^>]*src="/assets/(?:exchange-rate|image-priorities|storefront-(?:catalog|gallery-strip|'
    r'finish-picker|photos)|java-storefront-navigation|saad-showcase)-[^"]+\.js"[^>]*></script>'
)


def optimize_branches(output):
    target = output / 'branches' / 'index.html'
    page = target.read_text()
    before, main = page.split('<main>', 1)
    content, after = main.split('</main>', 1)
    contact, = CONTACT.findall(content)
    contact, link_count = re.subn(
        r'href="https://maps\.google\.com/\?cid=2144353980955415821"([^>]*?)'
        r'aria-label="موقع فرع عين ترما على الخريطة"(><svg[^>]*>.*?</svg>)الخريطة</a>',
        r'href="https://www.google.com/maps/dir/?api=1&amp;destination=33.5121373%2C36.3516427"\1'
        r'aria-label="الاتجاهات إلى فرع عين ترما"\2الاتجاهات</a>',
        contact,
        flags=re.S,
    )
    if link_count != 1:
        raise ValueError("Expected one Ain Tarma map link in the branch directory.")
    page = before + '<main>' + contact + '</main>' + after

    def share_options(match):
        options = json.loads(unescape(match[1]))
        limited = {key: options[key] for key in ('contact', 'home')}
        return f'data-share-pages="{escape(json.dumps(limited, ensure_ascii=False), quote=True)}"'

    page = SHARE_OPTIONS.sub(share_options, page, count=1)
    page = CATALOG_SCRIPTS.sub('', page)
    page = re.sub(r'href="#(home|collections|favorites|cart)"', r'href="/#\1"', page)
    page = page.replace('id="brand-since">', 'id="brand-since" hidden>', 1)
    page = page.replace('aria-label="العودة للرئيسية" hidden>›</a>',
                        'aria-label="العودة للرئيسية">رجوع</a>', 1)
    page = page.replace('<a href="/branches/#contact"><span aria-hidden="true">☎',
                        '<a href="/branches/#contact" aria-current="page"><span aria-hidden="true">☎', 1)

    share, = SHARE_SCRIPT.findall(page)
    source = (output / share.lstrip('/')).read_text()
    source = source.replace('if (currentEdition?.ids.includes(current)',
                            'if (typeof currentEdition !== "undefined" && currentEdition?.ids.includes(current)', 1)
    source += '\n' + Path(__file__).with_name('branches_page.js').read_text()
    digest = sha256(source.encode()).hexdigest()[:12]
    script = f'/assets/branches-page-{digest}.js'
    (output / script.lstrip('/')).write_text(source)
    target.write_text(page.replace(f'src="{share}"', f'src="{script}"', 1))
