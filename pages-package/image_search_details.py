"""Refine product photo descriptions and discovery without touching image delivery."""
from collections import defaultdict
from html import escape, unescape
from pathlib import PurePosixPath
import re
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

from image_policy import PageImages
from saad_image_sitemap import BASE, CANONICAL, IMAGE, SITEMAP, LD

HTML = re.compile(r'<html\b[^>]*>')
SECTION = re.compile(r'<(/?)section\b[^>]*>')
NUMBERED = re.compile(r'\s*·\s*([0-9]+)\s*$')
ALT = re.compile(r'''(?<![\w-])alt\s*=\s*(?:"[^"]*"|'[^']*')''', re.I)
DETAILS = (
    ('glass-front', 'تفاصيل الواجهة الزجاجية'), ('fittings', 'تفاصيل التجهيزات'),
    ('headrests', 'تفاصيل مساند الرأس'), ('headrest', 'تفاصيل مسند الرأس'),
    ('interior', 'لقطة من الداخل'), ('front', 'لقطة أمامية'),
    ('side', 'لقطة جانبية'), ('angle', 'لقطة بزاوية'),
    ('detail', 'لقطة للتفاصيل'), ('details', 'لقطة للتفاصيل'),
    ('installed', 'بعد التركيب'), ('installation', 'تفاصيل التركيب'),
)

def attr(tag, name):
    v = re.search(r'(?:^|\s)' + re.escape(name) + r'="([^"]*)"', tag)
    return unescape(v[1]) if v else ''

def asset_url(value, output):
    if not isinstance(value, str) or not value:
        return None
    absolute = urljoin(BASE, value)
    parsed = urlsplit(absolute)
    path = unquote(parsed.path)
    if (f'{parsed.scheme}://{parsed.netloc}' != BASE or not path.startswith('/assets/')
        or '..' in path.split('/') or parsed.query or parsed.fragment
        or PurePosixPath(path).suffix.lower() not in {'.webp','.avif','.jpg','.jpeg','.png','.gif'}
        or not (output / path.lstrip('/')).is_file()):
        return None
    return absolute

def product_record(head, canonical):
    for match in LD.finditer(head):
        if '@type' not in match[1] or 'Product' not in match[1]:
            continue
        try:
            import json
            data=json.loads(match[1])
        except ValueError:
            continue
        pool=data if isinstance(data,list) else [data]
        for q in pool:
            if not isinstance(q,dict):
                continue
            candidates=q.get('@graph') or [q]
            for r in candidates:
                if isinstance(r,dict) and r.get('@type') in ('Product','ProductGroup') and isinstance(r.get('name'),str):
                    url=r.get('url')
                    if not url or urljoin(BASE,url)==canonical:
                        return r
    return None

def section(document, key):
    depth=0
    start=None
    for m in SECTION.finditer(document):
        if start is None:
            if not m[1] and attr(m[0],'id')==key:
                start=m.start()
                depth=1
        else:
            depth += -1 if m[1] else 1
            if depth==0:
                return start,m.end()
    return None

def colors_for_photos(record, output):
    source_colors=defaultdict(set)
    notes=[record]+[r for r in record.get('hasVariant',[]) if isinstance(r,dict)]
    for node in notes:
        c=node.get('color')
        if not isinstance(c,str) or not c.strip() or '/' in c or ',' in c:
            continue
        images=node.get('image', [])
        for raw in images if isinstance(images,list) else [images]:
            if isinstance(raw,dict):
                raw=raw.get('contentUrl') or raw.get('url')
            url=asset_url(raw,output)
            if url:
                source_colors[url].add(c.strip())
    return {u:next(iter(v)) for u,v in source_colors.items() if len(v)==1}

def photo_detail(url, primary):
    if not url or url==primary:
        return ''
    stem=re.sub(r'-[0-9a-f]{12}$','',PurePosixPath(unquote(urlsplit(url).path)).stem)
    return next((label for suffix,label in DETAILS if stem.endswith('-'+suffix)),'')

def refine_page(doc, key, record, output):
    s=section(doc,key)
    if not s:
        return doc,set(),0
    start,end=s
    markup=doc[start:end]
    parser=PageImages(markup,key,None,None)
    photos=[]
    primary=None
    for pos,raw,attrs,parents,hidden in parser.images:
        classes={part for p in parents for part in p.attrs.get('class','').split()}
        button=next((p for p in reversed(parents) if p.tag=='button'),None)
        src=asset_url(attrs.get('src'),output)
        if 'product-gallery' in classes and button and button.attrs.get('data-gallery-src'):
            full=asset_url(button.attrs['data-gallery-src'],output)
            if full:
                photos.append((pos,raw,attrs,full,'gallery'))
        elif 'tileable-gallery' in classes and not any(p.tag=='a' and p.attrs.get('href') for p in parents):
            if src:
                photos.append((pos,raw,attrs,src,'tileable'))
        elif 'product-image' in classes and src and not any(p.tag=='a' and p.attrs.get('href') for p in parents):
            if not primary:
                primary=src
            photos.append((pos,raw,attrs,src,'primary'))
    photo_colors=colors_for_photos(record,output)
    updates=[]
    for pos,raw,attrs,url,role in photos:
        label=(attrs.get('alt') or '').strip()
        numbered=NUMBERED.search(label)
        if not numbered and label:
            continue
        name=NUMBERED.sub('',label).strip() or record['name'].strip()
        color=photo_colors.get(url)
        if color and color.casefold() not in name.casefold():
            name+=' · '+color
        detail=photo_detail(url,primary)
        if detail:
            name+=' · '+detail
        elif numbered and url!=primary:
            name+=' · صورة إضافية '+numbered[1]
        new='alt="'+escape(name,quote=True)+'"'
        if ALT.search(raw):
            rewritten=ALT.sub(lambda _:new,raw,count=1)
        else:
            pos_end=raw.rfind('/>') if raw.endswith('/>') else raw.rfind('>')
            rewritten=raw[:pos_end]+' '+new+raw[pos_end:]
        if rewritten!=raw:
            updates.append((pos,raw,rewritten))
    for pos,raw,rewritten in reversed(updates):
        assert markup[pos:pos+len(raw)]==raw
        markup=markup[:pos]+rewritten+markup[pos+len(raw):]
    return doc[:start]+markup+doc[end:],{p[3] for p in photos},len(updates)

def improve_image_search(output):
    tag=lambda ns,local:f'{{{ns}}}{local}'
    loc=tag(SITEMAP,'loc')
    iloc=tag(IMAGE,'loc')
    sitemap=ET.parse(output/'sitemap.xml')
    imagefile=output/'product-images.xml'
    images=ET.parse(imagefile)
    root=images.getroot()
    nodes={}
    known=defaultdict(set)
    for entry in root:
        url=entry.findtext(loc)
        if url:
            nodes.setdefault(url,entry)
            known[url].update(n.findtext(iloc) for n in entry.findall(tag(IMAGE,'image')))
    seen=set()
    pages=labels=new_images=changed_maps=0
    for entry in sitemap.getroot():
        canonical=entry.findtext(loc)
        if not canonical or canonical in seen:
            continue
        seen.add(canonical)
        url=urlsplit(canonical)
        p=unquote(url.path)
        if f'{url.scheme}://{url.netloc}'!=BASE or '..' in p.split('/') or not p.endswith('/') or url.query or url.fragment:
            continue
        page=output/p.lstrip('/')/'index.html'
        if not page.is_file():
            continue
        doc=page.read_text()
        head=doc.split('</head>',1)[0] if '</head>' in doc else doc
        if CANONICAL.findall(head)!=[canonical]:
            continue
        header=HTML.search(doc)
        model=(attr(header[0],'data-java-model') or attr(header[0],'data-screen')) if header else ''
        if not model:
            continue
        record=product_record(doc,canonical)
        if not record:
            continue
        pages+=1
        revised,gallery,count=refine_page(doc,model,record,output)
        if count:
            page.write_text(revised)
            labels+=count
        additions=sorted(gallery-known[canonical])
        if additions:
            if canonical not in nodes:
                nodes[canonical]=ET.SubElement(root,tag(SITEMAP,'url'))
                ET.SubElement(nodes[canonical],loc).text=canonical
            changed_maps+=1
            for u in additions:
                ET.SubElement(ET.SubElement(nodes[canonical],tag(IMAGE,'image')),iloc).text=u
                known[canonical].add(u)
                new_images+=1
    if new_images:
        ET.register_namespace('',SITEMAP)
        ET.register_namespace('image',IMAGE)
        images.write(imagefile,encoding='utf-8',xml_declaration=True)
    return pages, labels, new_images, changed_maps
