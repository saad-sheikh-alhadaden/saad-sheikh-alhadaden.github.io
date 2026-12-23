"""Publish the owner-approved KRON shower in position eleven, preserving other products."""
from html import escape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from goccia_products import get_panel, personalize_head, schema_tag
from home_showcase import asset
from meccanica_product import BASE, CATALOG, SCHEMA, TEAM, dump, replace_once

SLUG = 'shower-kron'
ROUTE = '/' + SLUG + '/'
PARENT = '/smart-showers/'
AR = 'سيستم شاور كرون'
EN = 'System Shower Kron'
TITLE = f'{AR} | {TEAM}'
PRICE = 400
COLORS = {'ROSE GOLD': 'روز غولد', 'GOLD': 'ذهبي', 'GRAY': 'رمادي'}
IMAGE_COLORS = {'ROSE GOLD': 'روز جولد (Rose Gold)', 'GOLD': 'ذهبي', 'GRAY': 'رمادي'}
DEFAULT = 'GOLD'
DESCRIPTION = ('اخترنا KRON لمن يفضّلون التحكّم بالمقابض الدوّارة بدلاً من مفاتيح البيانو، '
    'وللحمّامات ذات ضغط المياه المحدود التي تبحث عن نظام دش ميكانيكي بتصميم راقٍ. '
    'خطوط هندسية نقية، وزوايا ناعمة، ومقبضان بتصميم مربّع يتيحان ضبط الحرارة واختيار أحد مخارج المياه الثلاثة: '
    'رأس دش علوي واسع بتصميم مستطيل، وسماعة يدوية بحامل قابل لضبط الارتفاع، ومصب مياه انسيابي. '
    'يجمع هذا النظام بين بساطة التحكّم وفخامة التفاصيل، ويتوفّر بتشطيبات Rose Gold وGold وGray. '
    'يعتمد أداء تدفّق المياه على ضغط التغذية الفعلي في المنزل.')
SNIPPET = 'سيستم شاور كرون من سعد، Made in Germany. مقابض دوّارة بدلاً من أزرار البيانو، ثلاثة مخارج للمياه، ثلاثة ألوان، بسعر $400.'
MEDIA = Path(__file__).with_name('kron-media')


def install_kron(output):
    template = (output / 'shower-mcpoloo/index.html').read_text(encoding='utf-8')
    target = output / SLUG / 'index.html'
    if target.exists():
        raise ValueError('KRON already present')
    catalog_path, = CATALOG.findall(template)
    catalog = (output / catalog_path.lstrip('/')).read_text(encoding='utf-8')
    photos = {color: [asset(output, f'{SLUG}-{color.lower().replace(" ", "-")}-{n}.webp',
        (MEDIA / f'{SLUG}-{color.lower().replace(" ", "-")}-{n}.webp').read_bytes()) for n in (1, 2)] for color in COLORS}
    cover = asset(output, f'{SLUG}-cover.webp', (MEDIA / f'{SLUG}-cover.webp').read_bytes())
    hero = photos[DEFAULT][0]
    # The gold full view was separately provided as a real color photo and as the card cover.
    # Keep the cover asset out of the gallery while retaining this real variant image.
    gallery = ''.join(
        f'<button type="button" data-gallery-src="{photo}" data-gallery-color="{color}" data-width="790" data-height="988" '
        f'aria-label="{AR} · {label} · {COLORS[color]}" aria-pressed="{str(color == DEFAULT and n == 1).lower()}"'
        f'{" hidden" if color != DEFAULT else ""}><img width="64" height="64" style="height:100%;object-fit:cover" '
        f'src="{photo}" alt="{AR} الألماني بلون {IMAGE_COLORS[color]} · {label}" loading="lazy" decoding="async"></button>'
        for color, paths in photos.items() for n, photo in enumerate(paths, 1)
        for label in ('النظام كاملاً' if n == 1 else 'تفاصيل مقابض التحكّم ومصب المياه',))
    options = ''.join(f'<button type="button" class="option" data-color="{c}" '
                      f'data-photo-label="{AR} · {label}" aria-pressed="{str(c == DEFAULT).lower()}">{c}</button>'
                      for c, label in COLORS.items())
    panel = f'''<section id="{SLUG}">
      <div class="product-image"><img width="790" height="988" src="{hero}" alt="{AR} الألماني بلون ذهبي" decoding="async" fetchpriority="high">
        <button class="circle" data-save type="button" aria-label="إضافة {EN} إلى المفضّلة" aria-pressed="false">♡</button></div>
      <div class="product-info"><nav class="catalog-trail" aria-label="مسار التصفح"><a href="/">الرئيسية</a><span aria-hidden="true">‹</span><a href="{PARENT}">الشاورات الذكية</a><span aria-hidden="true">‹</span><bdi aria-current="page">{AR}</bdi></nav>
        <p class="category">الشاورات الذكية</p>
        <div class="product-title-row"><h1 data-screen-heading>{AR}</h1><p class="product-model-name" dir="auto"><bdi dir="ltr">{EN}</bdi></p></div><span class="velato-origin" lang="en" dir="ltr">Made in Germany</span>
        <p class="price-tag">${PRICE}</p><div class="product-summary"><p class="product-description">{escape(DESCRIPTION)}</p></div>
        <p>اختر اللون</p><div class="options" aria-label="الألوان">{options}</div>
        <div class="product-gallery" role="group" aria-label="صور {AR}" style="margin-top:12px">{gallery}</div>
        <div class="qty"><span>الكمية</span><button type="button" data-quantity-change="-1" aria-label="تقليل الكمية">−</button><output data-quantity>1</output><button type="button" data-quantity-change="1" aria-label="زيادة الكمية">+</button></div>
        <div class="warranty"><strong>كفالة ذهبية 5 سنوات</strong><span>تبديل فوري خلال أول سنتين، وصيانة خلال السنوات الثلاث التالية.</span></div>
        <button class="action" data-add-cart type="button" style="width:100%">أضف إلى السلة — ${PRICE}</button>
      </div></section>'''
    schema = schema_tag({'@type':'Product','@id':BASE+ROUTE+'#product','url':BASE+ROUTE,'name':AR+' '+EN,
        'model':EN,'description':DESCRIPTION,'category':'الشاورات الذكية','sku':SLUG,'color':list(COLORS),
        'countryOfOrigin':{'@type':'Country','name':'Germany'},'image':[BASE+p for c in photos for p in photos[c]],
        'offers':{'@type':'Offer','url':BASE+ROUTE,'price':str(PRICE),'priceCurrency':'USD','seller':{'@type':'Organization','name':TEAM}}})
    crumbs = schema_tag({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':name,'item':BASE+url} for i,(name,url) in enumerate((('الرئيسية','/'),('الشاورات الذكية',PARENT),(AR,ROUTE)),1)]})
    document = personalize_head(replace_once(template, get_panel(template, 'shower-mcpoloo'), panel),
        ROUTE, TITLE, SNIPPET, schema.replace('<script type=', '<script id="store-product-schema" type=', 1)+crumbs, hero)
    # Correct the legacy Twitter title and description in the newly generated page only.
    for key,value in [('twitter:title',TITLE),('twitter:description',SNIPPET)]:
        document = re.sub(r'(<meta name="'+key+r'" content=")[^"]*"',lambda m:m[1]+escape(value,quote=True)+'"',document)
    target.parent.mkdir()
    target.write_text(document, encoding='utf-8')

    # Insert exactly between McPoloo and VERA in every existing rendering of this section.
    card = (f'<a class="hero mixer-product" href="{ROUTE}"><img width="790" height="988" '
            f'src="{cover}" alt="{AR} باللون الذهبي" decoding="async" loading="lazy">'
            f'<div class="mixer-product-copy"><strong>{AR}</strong> <small><bdi dir="ltr">{EN}</bdi></small> <span dir="ltr">${PRICE}</span></div></a>')
    section = re.compile(r'<section\b[^>]*\bid="showers"[^>]*>.*?</section>', re.S)
    link = re.compile(r'<a class="hero mixer-product" href="(/[^\"]+/)"[^>]*>')
    def add_card(m):
        grid = m[0]
        entries = list(link.finditer(grid))
        if len(entries) != 12 or entries[9][1] != '/shower-mcpoloo/' or entries[10][1] != '/shower-vera/':
            raise ValueError('Unexpected shower ordering before KRON')
        return grid[:entries[10].start()] + card + '\n' + grid[entries[10].start():]
    def add_list_schema(m):
        data = json.loads(m[2])
        if data.get('@type') != 'CollectionPage' or data.get('url') != BASE+PARENT:
            return m[0]
        entity=data['mainEntity']; items=entity['itemListElement']
        if len(items)!=12 or items[10]['url']!=BASE+'/shower-vera/':
            raise ValueError('Unexpected shower structured list')
        items.insert(10,{'@type':'ListItem','url':BASE+ROUTE,'name':AR+' '+EN})
        for i,item in enumerate(items,1): item['position']=i
        entity['numberOfItems']=len(items)
        return m[1]+dump(data)+m[3]
    changed=[]
    for page in output.rglob('index.html'):
        text=page.read_text(encoding='utf-8')
        updated,n=section.subn(add_card,text)
        if n:
            if n!=1: raise ValueError('Multiple shower grids')
            changed.append(page.relative_to(output).as_posix())
            if page == output / 'smart-showers/index.html': updated=SCHEMA.sub(add_list_schema,updated)
            page.write_text(updated,encoding='utf-8')
    if 'smart-showers/index.html' not in changed: raise ValueError('Missing shower section')

    # Register the same product for search, cart, favorites, share and the assistant index.
    before, = re.findall(r'"shower-mcpoloo"\s*:\s*\{"listOrder":\s*(\d+)',catalog)
    after, = re.findall(r'"shower-vera"\s*:\s*\{"listOrder":\s*(\d+)',catalog)
    if int(after)!=int(before)+1: raise ValueError('Unexpected catalog order')
    record={'listOrder':int(before)+.5,'listPath':ROUTE,'listLabel':AR+' · '+EN,'favoriteLabel':AR,'name':EN+' · '+AR,
        'search':f'{EN} {AR} نظام دش شاور كرون شاورات ذكية الشوارات الذكية دوش مقابض دوارة ضغط مياه منخفض بدون بيانو الماني Germany روز غولد ذهبي رمادي 400',
        'price':PRICE,'defaultColor':DEFAULT,'images':{c:photos[c][0] for c in COLORS},'favoriteKey':'saad-shower-kron-favorite','category':'showers'}
    catalog=replace_once(catalog,'const products = {','const products = {\n  "'+SLUG+'": '+dump(record)+',')
    # The existing shared back handler already derives the section from category=showers.
    new_catalog=asset(output,'storefront-catalog.js',catalog.encode())
    share=escape(dump({SLUG:{'path':ROUTE,'title':TITLE,'label':'مشاركة المنتج'}})[1:-1],quote=True)
    for page in output.rglob('index.html'):
        html=page.read_text(encoding='utf-8')
        if catalog_path in html:
            updated=html.replace(catalog_path,new_catalog).replace('data-share-pages="{','data-share-pages="{'+share+',',1)
            page.write_text(updated,encoding='utf-8')
    ns='http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('',ns)
    sitemap=output/'sitemap.xml'; tree=ET.parse(sitemap)
    root=tree.getroot(); loc='{'+ns+'}loc'
    if any(n.text==BASE+ROUTE for n in root.iter(loc)): raise ValueError('KRON already in sitemap')
    ET.SubElement(ET.SubElement(root,'{'+ns+'}url'),loc).text=BASE+ROUTE
    tree.write(sitemap,encoding='utf-8',xml_declaration=True)
