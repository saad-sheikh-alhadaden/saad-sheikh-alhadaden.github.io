"""Publish catalogue facts on the existing, crawlable storefront URLs."""
from html import escape, unescape
import json
import re
from urllib.parse import urlsplit

from catalog_search_copy import COLLECTIONS, FINISHES, PRODUCT_NAMES

SCHEMA = re.compile(r'(<script\b[^>]*\btype="application/ld\+json"[^>]*>)(.*?)</script>', re.S)
ARABIC = re.compile(r'[ء-ي]')
SPLIT_NAME = re.compile(r'\s+(?:—|\|)\s+')
BRAND = 'شركة سعد شيخ الحدادين'
ORIGIN = 'https://saad1910.com'
FINISH_WORD = re.compile(r'(?<![A-Za-z])(?:' + '|'.join(
    re.escape(label) for label in sorted(FINISHES, key=len, reverse=True)) + r')(?![A-Za-z])', re.I)
DIMENSION = re.compile(r'Ø?\d+(?:[.,]\d+)?(?:\s*[x×]\s*\d+(?:[.,]\d+)?){0,2}\s*(?:cm|سم)\b', re.I)
CHOICES = re.compile(r'<button\b[^>]*\bdata-color="([^"]*)"[^>]*>\s*<bdi[^>]*>([^<]*)</bdi>', re.I)
INTRO = re.compile(r'(<p class="catalog-intro">)(.*?)(</p>)', re.S)


def clean(value):
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', value)).split())


def finish(value):
    return ' و'.join(FINISHES.get(part.strip().casefold(), part.strip())
                     for part in value.split('&'))


def finishes(data):
    raw = data.get('color', [])
    values = raw if isinstance(raw, list) else raw.split(' / ')
    return list(dict.fromkeys(finish(value) for value in values if value))


def schema_json(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')


def meta(page, title, description):
    values = {'og:title': title, 'twitter:title': title, 'description': description,
              'og:description': description, 'twitter:description': description}
    page = re.sub(r'<title>.*?</title>', lambda _: '<title>' + escape(title) + '</title>', page, count=1, flags=re.S)
    return re.sub(r'(<meta (?:name|property)="([^"]+)" content=")([^"]*)(")', lambda m:
                  m[1] + escape(values[m[2]]) + m[4] if m[2] in values else m[0], page)


def align_product_image(page, panel, data, output):
    hero = re.search(r'<div class="product-image(?: [^"]*)?"[^>]*>.*?(<img\b[^>]*>)', panel, re.S)
    images = data.get('image')
    if not hero or not images:
        return page
    attributes = {key: unescape(value) for key, value in re.findall(r'([\w-]+)="([^"]*)"', hero[1])}
    src = attributes.get('src', '')
    if not src.startswith('/assets/') or not (output / src.lstrip('/')).is_file():
        return page
    cover = ORIGIN + src
    # Match the default product photo while retaining already published alternate finishes.
    if isinstance(images, list):
        if images[0] != cover:
            data['image'] = [cover, *(image for image in images if image != cover)]
    elif cover != images:
        data['image'] = [cover, images]

    preview = re.search(r'<meta property="og:image" content="([^"]*)">', page)
    if not preview or unescape(preview[1]) == cover:
        return page
    values = {'og:image': cover, 'twitter:image': cover,
              'og:image:alt': attributes.get('alt'), 'twitter:image:alt': attributes.get('alt'),
              'og:image:width': attributes.get('width'), 'og:image:height': attributes.get('height')}
    return re.sub(r'(<meta (?:name|property)="([^"]+)" content=")[^"]*(">)',
                  lambda m: m[0] if m[2] not in values else (
                      m[1] + escape(values[m[2]]) + m[3] if values[m[2]] else ''), page)


def product_name(key, data):
    if key in PRODUCT_NAMES:
        return PRODUCT_NAMES[key]
    parts = SPLIT_NAME.split(data['name'])
    arabic = [part for part in parts if ARABIC.search(part)]
    other = [part for part in parts if part not in arabic]
    label = ' '.join(arabic) or data['name']
    label = re.sub(r' · (?:Chrome|Gold)$', '', label, flags=re.I)
    label = label.replace('خلاط مغسلة توب', 'خلاط مغسلة طويل')
    if key.startswith('granite-'):
        return parts[0]
    if key.startswith('led-mirror-'):
        return label.replace('مرآة ', 'مرآة حمام LED ').replace('Ø', 'قطر ')
    if key.startswith('cabinet-'):
        return 'مغسلة حمام مع خزانة ' + data['model']
    label = re.sub(r'^تواليت (معلق|أرضي)', r'كرسي تواليت \1', label)
    if 'porcelain-basin' in key:
        label = label.replace('مغسلة معلّقة', 'مغسلة بورسلان معلّقة', 1)
    if 'decorative-vessel-basin' in key:
        shape = re.match(r'جرن مغسلة ديكور (بيضاوي|مستطيل|دائري|مربّع|مربع)', data.get('description', ''))
        if shape:
            label = label.replace('جرن مغسلة ديكور', shape[0], 1)
    model = data.get('model') or ' '.join(other)
    model = re.sub(r'^(?:(?:stand |wall )?kitchen mixer|tall mixer|wall toilet|floor toilet|freestanding basin|system shower)\s+', '', model, flags=re.I)
    # Generic English translations on accessories are available on the product itself.
    if not data.get('model') and not re.search(r'\d', model) and not re.search(r'(?:kitchen-mixer|toilet-|freestanding-basin|gessi-venti)', key):
        model = ''
    if model and model.casefold() not in FINISHES and model.casefold() not in label.casefold() and not ARABIC.search(model):
        label += ' ' + model
    return label


def product_details(key, data, panel, granite, catalog_source):
    colors = finishes(data)
    name = product_name(key, data)
    choices = [(unescape(value), clean(text)) for value, text in CHOICES.findall(panel)]
    sizes = [text for _, text in choices if DIMENSION.fullmatch(text)]
    if not sizes and "data-jacuzzi-product" in panel:
        size_options = (unescape(label) for label in re.findall(r'data-size-label="([^"]+)"', panel))
        sizes = list(dict.fromkeys(re.sub(r"\s*[xX×]\s*", " × ", label)
                                   for label in size_options if DIMENSION.fullmatch(label)))
    if not sizes:
        raw = data.get('size', [])
        sizes = raw if isinstance(raw, list) else [raw]
    if not sizes:
        line = re.search(r'(?:Size:\s*(?:</strong>\s*)?)([^<]{2,45})', panel, re.I)
        if line:
            sizes = DIMENSION.findall(line[1])
    if sizes:
        data['size'] = sizes[0] if len(sizes) == 1 else sizes
    if key in granite and isinstance(data.get('offers'), dict) and data['offers'].get('@type') == 'AggregateOffer':
        prices = [granite[key]['prices'][value] for value, label in choices if DIMENSION.fullmatch(label)]
        if prices:
            data['offers'].update(lowPrice=min(prices), highPrice=max(prices), offerCount=len(prices))
    offer = data.get('offers')
    if isinstance(offer, dict) and offer.get('@type') == 'AggregateOffer' and 'offerCount' not in offer:
        row = re.search(r'^\s*"' + re.escape(key) + r'": (\{[^\n]*\}),?$', catalog_source, re.M)
        if row:
            variant_prices = [price for price in json.loads(row[1]).get('prices', {}).values()
                              if type(price) in (int, float) and price > 0]
            if variant_prices and (min(variant_prices), max(variant_prices)) == (offer['lowPrice'], offer['highPrice']):
                offer['offerCount'] = len(variant_prices)
    title = name
    if len(colors) == 1 and colors[0] not in name.replace('دهبي', 'ذهبي') and ARABIC.search(colors[0]):
        title += ' – ' + colors[0]
    if len(sizes) == 1:
        size = sizes[0].replace('cm', 'سم')
        if size not in title:
            title += ' – ' + size
    text = data.get('description', '').strip()
    if key in granite:
        actual = re.search(r'<p class="product-description"[^>]*>(.*?)</p>', panel, re.S)
        if actual:
            text = clean(actual[1])
    # Translate recorded finish names in the prose while retaining model names such as Nero White.
    raw = data.get('color', [])
    source_colors = raw if isinstance(raw, list) else raw.split(' / ')
    if source_colors:
        for original in sorted(source_colors, key=len, reverse=True):
            if original and finish(original) != original:
                text = re.sub(r'((?:بتشطيب|بلون|بلوني|باللون|بألوان|بالألوان|،|/|و)\s*)'
                              + re.escape(original) + r'(?![A-Za-z])',
                              lambda m: m[1] + finish(original), text, flags=re.I)
        text = re.sub(r' (?:/ )(?=[ء-ي])', ' أو ', text)
    if isinstance(data.get('offers'), list):
        prices = {offer.get('price') for offer in data['offers']}
        if len(prices) > 1:
            text = re.sub(r'\s*\$\d+(?:\.\d+)?\.', '', text)
    if len(colors) > 1 and not all(color in text for color in colors):
        text = text.rstrip(' .،') + '. التشطيبات المتاحة تشمل ' + '، '.join(colors) + '.'
    if sizes and not any(size in text or size.replace('cm', 'سم') in text for size in sizes):
        text = text.rstrip(' .،') + '. المقاس ' + ' أو '.join(size.replace('cm', 'سم') for size in sizes) + '.'
    if colors:
        data['color'] = colors[0] if len(colors) == 1 else colors
    data.update(name=name, description=text)
    return title, text, name


def section_bounds(page):
    heading = page.index('<h1')
    start = page.rindex('<section', 0, heading)
    return start, page.index('</section>', heading) + len('</section>')


def catalog_links(panel, known, key):
    cards = re.sub(r'<(nav|header)\b[^>]*>.*?</\1>', '', panel, flags=re.S)
    children = []
    for tag in re.findall(r'<a\b[^>]+>', cards):
        href = re.search(r'\bhref="(/[^"]*)"', tag)
        if not href or re.search(r'class="(?:contact-card|action)\b', tag):
            continue
        path = urlsplit(unescape(href[1])).path.strip('/')
        if path in known and path != key and path not in children:
            children.append(path)
    return children


def arabic_photo(match):
    label = unescape(match[2])
    if 'باللون ' in label:
        prefix, suffix = label.rsplit('باللون ', 1)
        label = prefix + 'باللون ' + finish(suffix)
    elif ' · ' in label:
        label = ' · '.join(finish(part) if FINISH_WORD.fullmatch(part) or ' & ' in part else part
                           for part in label.split(' · '))
    return match[1] + '="' + escape(label) + '"'


def install_catalog_search(output):
    records = {}
    for path in sorted(output.rglob('index.html')):
        key = path.parent.relative_to(output).as_posix()
        page = path.read_text()
        head = page.split('<div class="app"', 1)[0]
        if not re.search(r'<html\b[^>]*\bdata-screen=', head) or key.split('/')[0] == 'java-mix':
            continue
        graphs = [json.loads(m[2]) for m in SCHEMA.finditer(head)]
        data = next((node for node in graphs if node.get('@type') in ('Product', 'CollectionPage')), None)
        if data:
            start, end = section_bounds(page)
            records[key] = (path, data, page[start:end])
    # Some granite selectors expose an additional double basin. Read its price from the cart catalogue.
    home = (output / 'index.html').read_text()
    asset = re.search(r'(/assets/storefront-catalog-[a-f0-9]+\.js)', home)[1]
    source = (output / asset.lstrip('/')).read_text()
    granite = {key: json.loads(value) for key, value in re.findall(r'^\s*"(granite-[^"]+)": (\{[^\n]*\}),?$', source, re.M)}
    details = {}
    members = {}
    for key, (_, data, panel) in records.items():
        if data['@type'] == 'Product':
            details[key] = product_details(key, data, panel, granite, source)
        else:
            title, desc = COLLECTIONS.get(key, (data['name'], data.get('description', '')))
            details[key] = (title, desc, title)
            members[key] = catalog_links(panel, records, key)
    for key, (path, data, panel) in records.items():
        page = path.read_text()
        title, desc, name = details[key]
        if key in members:
            children = members[key]
            if not children:
                raise ValueError(f'No catalogue links found on {key}')
            data.update(name=name, description=desc)
            data['mainEntity'] = {'@type': 'ItemList', 'numberOfItems': len(children), 'itemListElement': [
                {'@type': 'ListItem', 'position': i, 'url': records[child][1]['url'], 'name': details[child][2]}
                for i, child in enumerate(children, 1)]}
            if 'hasPart' in data:
                data['hasPart'] = [{'@type': records[child][1]['@type'], '@id': records[child][1]['url']}
                                   for child in children]
            if key in COLLECTIONS:
                intro = "سواء كنت تبحث عن تصميم معلّق يوفر المساحة، أو جرن ديكور يبرز فخامة الحمام، أو كابينت للتخزين؛ ستجد هنا المقاس والخامة التي تناسبك." if key == "washbasins" else desc
                if INTRO.search(panel):
                    panel = INTRO.sub(lambda m: m[0] if '<a ' in m[2] else m[1] + escape(intro) + m[3], panel, count=1)
                else:
                    # Put the buying context below the cards without moving the first row of products.
                    end = panel.find('<nav class="catalog-trail"')
                    if end == -1:
                        end = panel.index('</section>')
                    panel = panel[:end] + '<p class="catalog-intro">' + escape(intro) + '</p>' + panel[end:]
        elif not data.get('category'):
            parent = next((section for section in members if key in members[section]), None)
            if parent:
                data['category'] = details[parent][2].split(' في دمشق')[0]
        panel = re.sub(r'\b(alt|aria-label)="([^"]*)"', arabic_photo, panel)
        if key not in members:
            # Keep color-switch image descriptions localized when the customer chooses another finish.
            def photo_option(m):
                value = unescape(m[2])
                translated = finish(value)
                if value == translated:
                    return m[0]
                return m[1] + ' data-photo-label="' + escape(name + ' · ' + translated) + '"'
            panel = re.sub(r'(<button\b[^>]*?\bdata-color="([^"]*)")', photo_option, panel)
        start, end = section_bounds(page)
        page = page[:start] + panel + page[end:]
        # Keep carefully curated titles on sections that already have local shopping copy.
        if key not in members or key in COLLECTIONS:
            page = meta(page, title + ' | ' + BRAND, desc)
        if key not in members and data['@type'] == 'Product':
            page = align_product_image(page, panel, data, output)
        page = SCHEMA.sub(lambda m: m[1] + schema_json(data) + '</script>'
                          if json.loads(m[2]).get('@type') == data['@type'] else m[0], page)
        path.write_text(page)
    print(f'Prepared Arabic search metadata for {len(records) - len(members)} products and {len(members)} collections.')
