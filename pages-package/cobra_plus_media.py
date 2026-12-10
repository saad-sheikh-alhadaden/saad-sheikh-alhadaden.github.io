"""Publish the replacement Cobra Plus cover and finish-specific product album."""

from html import escape
import json
from pathlib import Path
import re

from home_showcase import asset

SOURCE = Path(__file__).with_name('cobra-plus-media')
PRODUCT = '/cobra-plus-2027/'
BASE = 'https://saad1910.com'
COVER_ALT = 'خلاط مغسلة كوبرا بلس روز غولد مع تدفّق الشلال'
COLORS = {'Rose gold': ('rose-gold', 'روز غولد'), 'Gold': ('gold', 'ذهبي'), 'Chrome': ('chrome', 'كروم')}
VIEWS = ('لقطة جانبية مع تدفّق الماء', 'لقطة علوية مع تدفّق الماء', 'لقطة أمامية مع تدفّق الماء',
         'لقطة بزاوية جانبية', 'لقطة أمامية', 'تفاصيل الفوّهة من الأعلى')
CARD = re.compile(r'<a\b[^>]*\bhref="/cobra-plus-2027/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section id="cobra">.*?</section>', re.S)
HERO = re.compile(r'<img\b[^>]*\bid="cobra-product-image"[^>]*>')
SCHEMA = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)


def photos(output):
    def publish(name):
        return asset(output, f'cobra-plus-{name}.webp', (SOURCE / f'{name}.webp').read_bytes())

    cover = publish('cover')
    albums = {color: [(publish(f'{key}-{i:02}'), f'كوبرا بلس {label} · {view}')
                      for i, view in enumerate(VIEWS, 1)] for color, (key, label) in COLORS.items()}
    return cover, albums


def cobra_catalog_images(main, output):
    cover, albums = photos(output)
    old = ('images: {"Gold": "/assets/cobra-finish-1.webp", "Chrome": "/assets/cobra-finish-2.webp", '
           '"Rose gold": "/assets/cobra-finish-3.webp"}')
    if main.count(old) != 1:
        raise ValueError('Expected exactly one Cobra Plus catalog image map')
    finishes = {color: items[0][0] for color, items in albums.items()}
    finishes['Rose gold'] = cover
    return main.replace(old, 'images: ' + json.dumps(finishes), 1)


def revised_img(tag, cover):
    tag = re.sub(r'\s+(?:srcset|sizes)="[^"]*"', '', tag)
    for attr, value in (('src', cover), ('alt', COVER_ALT), ('width', '790'), ('height', '988')):
        attr_rx = rf'(\s{attr}=)"[^"]*"'
        if re.search(attr_rx, tag):
            tag = re.sub(attr_rx, lambda m: f'{m[1]}"{value}"', tag, count=1)
        else:
            tag = tag[:-1] + f' {attr}="{value}">'
    return tag


def install_cobra_plus_album(output):
    cover, albums = photos(output)
    product = output / PRODUCT.strip('/') / 'index.html'
    cards_changed = 0

    def revise_card(match):
        nonlocal cards_changed
        revised, count = re.subn(r'<img\b[^>]*\bsrc="/assets/cobra-finish-[123]\.webp"[^>]*>',
                                 lambda m: revised_img(m[0], cover), match[0], count=1)
        cards_changed += count
        return revised

    for page in output.rglob('index.html'):
        original = page.read_text()
        if 'href="/cobra-plus-2027/' not in original:
            continue
        revised = CARD.sub(revise_card, original)
        if revised != original:
            page.write_text(revised)
    if cards_changed < 2:
        raise ValueError('Missing Cobra Plus cards')

    # The existing gallery controls handle real color choices, arrows, and swipe.
    # Start on the approved Rose Gold cover, with the six actual angles after it.
    all_photos = [('Rose gold', cover, COVER_ALT)] + [
        (color, path, alt) for color, group in albums.items() for path, alt in group
    ]
    buttons = []
    for color, path, label in all_photos:
        chosen = 'true' if path == cover else 'false'
        hidden = ' hidden' if color != 'Rose gold' else ''
        buttons.append(f'<button type="button" data-gallery-src="{path}" data-gallery-color="{color}" '
                       f'data-width="790" data-height="988" aria-label="{escape(label, quote=True)}" '
                       f'aria-pressed="{chosen}"{hidden}>'
                       f'<img src="{path}" width="790" height="988" alt="" loading="lazy" decoding="async"></button>')
    gallery = '<div class="product-gallery" role="group" aria-label="صور المنتج">' + ''.join(buttons) + '</div>'

    def revise_panel(match):
        panel, count = HERO.subn(lambda m: revised_img(m[0], cover), match[0])
        if count != 1 or panel.count('<div class="product-info">') != 1:
            raise ValueError('Missing Cobra Plus photo controls')
        return panel.replace('<div class="product-info">', '<div class="product-info">' + gallery, 1)

    html, count = PANEL.subn(revise_panel, product.read_text())
    if count != 1:
        raise ValueError('Missing Cobra Plus product panel')
    html = re.sub(r'(<meta\b[^>]*(?:property="og:image"|name="twitter:image")[^>]*content=")[^"]+(")',
                  lambda m: m[1] + BASE + cover + m[2], html)

    def revise_schema(match):
        data = json.loads(match[2])
        data['image'] = [BASE + path for _, path, _ in all_photos]
        return match[1] + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + match[3]

    html, count = SCHEMA.subn(revise_schema, html)
    if count != 1:
        raise ValueError('Missing Cobra Plus product image metadata')
    product.write_text(html)
