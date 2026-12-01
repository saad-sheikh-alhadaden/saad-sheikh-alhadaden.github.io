"""Audit image resources and set fetch hints without reserializing the storefront."""
from html import escape
from html.parser import HTMLParser
from pathlib import PurePosixPath
import posixpath
import re
from urllib.parse import unquote, urlsplit

VOID = set("area base br col embed hr img input link meta param source track wbr".split())
IMAGE_ATTR = re.compile(r'''\s+(src|alt|loading|decoding|fetchpriority)\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)''', re.I)


class Element:
    def __init__(self, tag, attrs, hidden):
        self.tag = tag
        self.attrs = attrs
        self.hidden = hidden
        self.text = []


class PageImages(HTMLParser):
    def __init__(self, source, route, assets, logo):
        super().__init__(convert_charrefs=True)
        self.route, self.assets, self.logo = route, assets, logo
        self.stack, self.images = [], []
        self.line_offsets = [0] + [m.end() for m in re.finditer('\n', source)]
        self.h1_count = 0
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        hidden = 'hidden' in attrs or (self.stack and self.stack[-1].hidden) or (tag == 'dialog' and 'open' not in attrs)
        if tag == 'img':
            row, col = self.getpos()
            self.images.append((self.line_offsets[row-1] + col, self.get_starttag_text(), attrs,
                                tuple(self.stack), bool(hidden)))
        elif tag not in VOID:
            self.stack.append(Element(tag, attrs, bool(hidden)))
            if tag == 'h1':
                self.h1_count += 1

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1].tag == tag:
            self.stack.pop()
        elif tag not in VOID:
            for i in range(len(self.stack)-1, -1, -1):
                if self.stack[i].tag == tag:
                    del self.stack[i:]
                    break

    def handle_data(self, data):
        if data.strip():
            for node in reversed(self.stack):
                if node.tag in ('a', 'button', 'label'):
                    node.text.append(data.strip())
                    break

    def location(self, attrs):
        source = attrs.get('src') or ''
        if not source and 'data-mirror-photo' in attrs:
            source = '/assets/led-mirror-oval-90x45-chrome.webp'
        if not source and 'data-share-image' in attrs:
            source = self.logo
        url = urlsplit(source)
        if not source or (url.scheme or url.netloc) and (url.scheme, url.netloc) != ("https", "saad1910.com"):
            raise ValueError(f'Unexpected image source on {self.route}: {source}')
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(self.route), unquote(url.path)))
        if resolved not in self.assets and '/' + url.path in self.assets:
            source = '/' + url.path
            resolved = unquote(source)
        if resolved not in self.assets:
            raise ValueError(f'Missing image on {self.route}: {source}')
        return source

    def label(self, attrs, parents, src):
        if attrs.get('alt', '').strip():
            return attrs['alt']
        if 'data-share-image' in attrs:
            return 'معاينة الصورة عند مشاركة المنتج'
        if 'data-mirror-photo' in attrs:
            return 'مرآة حمام بيضاوية بإطار كروم، 90 × 45 سم'
        if src == self.logo:
            return 'شعار شركة سعد شيخ الحدادين'
        for node in reversed(parents):
            if node.tag not in ('a', 'button', 'label'):
                continue
            label = node.attrs.get('aria-label') or ' '.join(node.text)
            if label.strip():
                return ' '.join(label.split())
        # Decorative compositions sometimes have several distinct images in the same link.
        stem = re.sub(r'-[0-9a-f]{12,}$', '', PurePosixPath(src).stem)
        return ' '.join(stem.replace('-', ' ').replace('_', ' ').split())

    def apply(self, source):
        parts, cursor, leading = [], 0, 0
        for offset, raw, attrs, parents, hidden in self.images:
            src = self.location(attrs)
            is_brand = any(n.tag == 'header' for n in parents)
            priority = not hidden and not is_brand and leading < 4
            if priority:
                leading += 1
            additions = {'src': src, 'alt': self.label(attrs, parents, src), 'decoding': 'async'}
            if priority:
                additions['fetchpriority'] = 'high'
            elif hidden or not is_brand:
                additions['loading'] = 'lazy'
            suffix = '/>' if raw.endswith('/>') else '>'
            clean = IMAGE_ATTR.sub('', raw[:-len(suffix)])
            updated = clean + ''.join(f' {k}="{escape(v, quote=True)}"' for k,v in additions.items()) + suffix
            parts.extend((source[cursor:offset], updated))
            cursor = offset + len(raw)
        parts.append(source[cursor:])
        return ''.join(parts)
