"""Use actual model photos inside product pages; keep editorial card art outside."""
from collections import Counter
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
import json
import re
import subprocess

from image_policy import PageImages
from image_search_details import asset_url, attr, product_record, section
from saad_image_sitemap import BASE, CANONICAL

HTML = re.compile(r'<html\b[^>]*>')
BTN = re.compile(r'<button\b[^>]*>.*?</button>', re.S | re.I)
OPEN = re.compile(r'<button\b[^>]*>', re.I)
CAT = re.compile(r'<script\b[^>]*\bsrc="(/assets/storefront-catalog-[a-f0-9]+\.js)"')
NAMED_COVER = re.compile(r'(?:^|[-_])cover(?:[-_]|$)', re.I)
LABEL_COVER = re.compile(r'^(?:ال)?غلاف(?:\s|$)|^cover(?:\s|$)', re.I)


def named_cover(path):
    return bool(path and NAMED_COVER.search(PurePosixPath(unquote(urlsplit(path).path)).stem))


def set_attrs(tag, updates, remove=()):
    ending = '/>' if tag.endswith('/>') else '>'
    keys = '|'.join(map(re.escape, tuple(updates) + tuple(remove)))
    clean = re.sub(r'\s+(?:'+keys+r')\s*=\s*(?:"[^"]*"|\x27[^\x27]*\x27|[^\s>]+)', '', tag[:-len(ending)], flags=re.I)
    return clean + ''.join(f' {k}="{escape(str(v), quote=True)}"' for k, v in updates.items()) + ending


def rewrite(doc, key, get_asset, images):
    bounds = section(doc, key)
    if not bounds:
        return doc, 'no-panel'
    left, right = bounds
    panel = doc[left:right]
    if 'product-info' not in panel:
        return doc, 'not-product'
    heroes = [(o,t,a) for o,t,a,parents,_ in PageImages(panel,key,None,None).images
              if any('product-image' in p.attrs.get('class','').split() for p in parents)
              and not any(p.tag in ('a','button','picture') for p in parents)]
    if not heroes:
        return doc, 'no-simple-hero'
    off, hero, attrs = heroes[0]
    old = get_asset(attrs.get('src'))
    if not old:
        return doc, 'no-hero-asset'
    buttons = [(m, OPEN.match(m[0])[0]) for m in BTN.finditer(panel)]
    selected = {attr(t,'data-color') for _,t in buttons if attr(t,'data-color') and attr(t,'aria-pressed') == 'true'}
    color = next(iter(selected)) if len(selected) == 1 else ''
    variant = get_asset(images.get(color)) if color else None
    explicit = named_cover(old)
    if not explicit and not (LABEL_COVER.search(attrs.get('alt','')) and variant and variant != old):
        return doc, 'genuine-hero'
    gallery = [(m,t,get_asset(attr(t,'data-gallery-src'))) for m,t in buttons if attr(t,'data-gallery-src')]
    if gallery:
        def editorial(t, path):
            return path == old or (named_cover(path) and bool(LABEL_COVER.search(attr(t,'aria-label'))))
        real = [(m,t,path) for m,t,path in gallery if path and not editorial(t,path)]
        # Never strand another finish that has no separate real photo.
        real_colors = {attr(t,'data-gallery-color') for _,t,_ in real}
        orphaned = [t for _,t,path in gallery if editorial(t,path) and attr(t,'data-gallery-color') not in real_colors]
        if orphaned and any(attr(t,'data-gallery-color') or not real for t in orphaned):
            return doc, 'cover-only-option'
        colored = any(attr(t,'data-gallery-color') for _,t,_ in gallery)
        chosen = next(((m,t,path) for m,t,path in real
                       if not re.search(r'\s+hidden(?:\s|=|/?>)',t)
                       and (not colored or (color and attr(t,'data-gallery-color') == color))), None)
        if not chosen:
            return doc, 'no-matching-alternative'
        cm, ct, src = chosen
        w, h = attr(ct,'data-width'), attr(ct,'data-height')
        dims = {'width':w,'height':h} if all(v.isdecimal() and 0<int(v)<10000 for v in (w,h)) else {}
        label = attr(ct,'aria-label')
    elif color:
        if not variant or variant == old or named_cover(variant):
            return doc, 'no-matching-variant'
        src = variant
        dims = {}
        label = next((attr(t,'data-photo-label') for _,t in buttons if attr(t,'data-color') == color),'')
    else:
        return doc, 'no-alternative'
    edits = [(off, off+len(hero), set_attrs(hero, dict(src=urlsplit(src).path,
              alt=label or f'صورة المنتج · {color or key}',**dims), ('srcset','sizes')))]
    for m,t,path in gallery:
        if editorial(t,path):
            edits.append((m.start(),m.end(),''))
        else:
            pressed = str(m.start() == cm.start()).lower()
            if attr(t,'aria-pressed') != pressed:
                edits.append((m.start(),m.start()+len(t),set_attrs(t,{'aria-pressed':pressed})))
    for a,b,v in sorted(edits,reverse=True):
        panel = panel[:a]+v+panel[b:]
    return doc[:left]+panel+doc[right:], 'explicit' if gallery else 'variants'


def install_card_only_covers(output):
    stats = Counter()
    catalogs = {}
    parser = Path(__file__).with_name('private-invitation')/'catalog.cjs'
    for f in output.rglob('index.html'):
        doc = f.read_text(encoding='utf-8')
        h = HTML.search(doc)
        if not h or 'class="product-image"' not in doc:
            continue
        key = attr(h[0],'data-java-model') or attr(h[0],'data-screen')
        if not key:
            continue
        head = doc.split('</head>',1)[0]
        canon = CANONICAL.findall(head)
        if len(canon) != 1 or not canon[0].startswith(BASE+'/') or not product_record(head,canon[0]):
            continue
        cat = CAT.search(doc)
        images = {}
        if cat:
            path = cat[1]
            if path not in catalogs:
                catalogs[path] = json.loads(subprocess.check_output(['node',str(parser),str(output/path[1:])],text=True))
            images = catalogs[path].get(key,{}).get('images',{})
        new, reason = rewrite(doc,key,lambda p:asset_url(p,output),images)
        stats[reason] += 1
        if new != doc:
            f.write_text(new,encoding='utf-8')
    return stats
