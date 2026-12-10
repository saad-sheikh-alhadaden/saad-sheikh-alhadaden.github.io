"""Replace only the photos displayed for the Avatar basin mixer."""
from pathlib import Path
import re

from home_showcase import asset

SOURCE = Path(__file__).with_name('avatar-media')
CARD = re.compile(r'<a\b[^>]*\bhref="/avatar/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
PANEL = re.compile(r'<section id="avatar">.*?</section>', re.S)
PHOTO_NAMES = {'cover': 'cover', 'front': 'front', 'side': 'angle', 'touch': 'detail'}


def photo_urls(output):
    return {f'/assets/avatar-{previous}{size}.webp': asset(
        output, f'avatar-gallery-{current}{size}.webp',
        (SOURCE / f'{current}{size}.webp').read_bytes())
        for previous, current in PHOTO_NAMES.items() for size in ('', '-thumb')}


def avatar_catalog_images(main, output):
    old = '/assets/avatar-cover.webp'
    if main.count(old) != 1:
        raise ValueError('Missing Avatar catalog cover')
    return main.replace(old, photo_urls(output)[old], 1)


def install_avatar_album(output):
    urls = photo_urls(output)
    old_cover = '/assets/avatar-cover.webp'
    cover = urls[old_cover]
    changed = 0

    def revise_card(match):
        nonlocal changed
        if old_cover not in match[0]:
            return match[0]
        changed += 1
        return match[0].replace(old_cover, cover)

    for page in output.rglob('index.html'):
        original = page.read_text()
        if 'href="/avatar/' not in original:
            continue
        revised = CARD.sub(revise_card, original)
        if revised != original:
            page.write_text(revised)
    if changed < 2:
        raise ValueError('Missing Avatar cards')

    product = output / 'avatar/index.html'
    html = product.read_text()
    for previous, current in urls.items():
        html = html.replace(previous, current)

    def revise_panel(match):
        panel = re.sub(r'(width=")840(" height=")1050(")', r'\g<1>790\g<2>988\3', match[0], count=1)
        def button(m):
            tag = re.sub(r'\s+data-(?:width|height)="[^"]*"', '', m[0])
            return tag[:-1] + ' data-width="790" data-height="988">'
        panel, count = re.subn(r'<button\b[^>]*\bdata-gallery-src="/assets/avatar-gallery-[^"]+\.webp"[^>]*>',
                               button, panel)
        if count != 4:
            raise ValueError('Expected four distinct Avatar photos, including the cover')
        return panel

    html, count = PANEL.subn(revise_panel, html)
    if count != 1:
        raise ValueError('Missing Avatar product')
    product.write_text(html)
