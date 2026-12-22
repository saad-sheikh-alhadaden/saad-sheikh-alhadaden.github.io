"""Target explicit duplicate snippets and image sitemap entries after storefront build."""
import re
from html import escape, unescape
from xml.etree import ElementTree as ET

SITEMAP = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE = "http://www.google.com/schemas/sitemap-image/1.1"
DESCRIPTION = re.compile(r'(<meta\s+name="description"\s+content=")([^"]+)(")', re.I)

DISTINCTIONS = {
    "floor-toilet-sofa": "كرسي كنباية أبيض، مقاس 65×47 سم.",
    "floor-toilet-sofa-black-gold": "كرسي كنباية بالأسود والذهبي، مقاس 65×47 سم.",
    "clearance-rova-piano-shower-gray": "شاور روفا بيانو باللون الرمادي.",
    "clearance-rova-piano-shower-black": "شاور روفا بيانو باللون الأسود.",
    "shower-elite": "شاور Elite.",
    "shower-lumina": "شاور Lumina.",
    "shower-pure-plus": "شاور Pure Plus.",
    "shower-hydro-nova": "شاور Hydro Nova.",
    "shower-spa-pro-titanium": "شاور Spa Pro Titanium.",
    **{f"german-{slug}-{kind}": f"التشطيب: {finish}."
       for slug, finish in (("gray", "رمادي"), ("brushed-gold", "ذهبي مفرّش"))
       for kind in ("bath-mixer", "bidet-mixer", "basin-mixer", "bar", "sprayer")},
}


SHOPPING_SNIPPETS = {
    "piano-sink-2027": "مجلى مطبخ بيانو 2027 مقاس 75×45 سم، ستانلس ستيل 304، مع شاشة حرارة تعمل بتدفّق الماء وقاعدة موبايل. شوف الصور والألوان والأسعار بمتجر سعد.",
    "granite-travertino-illuminated": "مغسلة غرانيت ترافنتينو بيج مضاءة، مقاس 60×50 أو 80×50 سم، مع رف ديكور ومراية بإضاءة لمس بثلاث درجات. شوف الصور والأسعار بمتجر سعد.",
    "kitchen-accessories": "ملحقات المجلى من سعد: غسالة كاسات تركب عحافة المجلى، حنفيات فلتر SR شكّ وجدارية، رف تنشيف قابل للطي، سلة خضار وفواكه، ولوح تقطيع. شوف الصور والأسعار.",
    "cup-washer": "غسالة أكواب (غسالة كاسات للمجلى) سوداء من متجر سعد. اشطف الكاسات والفناجين بضغطة واحدة، مع خمس نفاثات وتصريف مباشر إلى الحوض.",
    "sr-deck-kitchen-faucet": "حنفية فلتر مياه SR شكّ تركب على سطح المجلى. خط واحد لمياه الشرب، مع إمكانية وصلها بفلتر البيت. شوف الألوان والأسعار بمتجر سعد.",
    "sr-wall-kitchen-faucet": "حنفية فلتر مياه SR جدارية تركب عالحيط فوق المجلى. خط واحد لمياه الشرب، مع إمكانية وصلها بفلتر البيت. شوف الألوان والأسعار بمتجر سعد.",
    "foldable-sink-drying-rack": "رف تنشيف صحون وأكواب قابل للطي، ينفرد فوق المجلى لتصريف المياه مباشرة إلى الحوض، وينلفّ بعد الاستعمال. شوف الصورة والسعر بمتجر سعد.",
    "sink-fruit-vegetable-basket": "سلة ومصفاة خضار وفواكه توضع فوق المجلى للغسل والتصفية مباشرة في الحوض. شوف صورة سلة المجلى والسعر بمتجر سعد.",
    "kitchen-cutting-board": "لوح تقطيع للمطبخ بمقبض مدمج يسهّل حمله وشطفه فوق المجلى. شوف صورة لوح التقطيع والسعر بمتجر سعد.",
    "kitchen-3in1": "خلاط مجلى ثلاثي 3 في 1 من متجر سعد، بمصبّ مرتفع ومخرجين في رأس واحد. تصفّح التشطيبات، ومنها الرمادي وPolished Black Nickel.",
    "catalogue": "كتالوجات متجر سعد للأدوات الصحية في سوريا: مجوهرات SAAD، خلاطات JAVA MIX، الدفن، تشكيلة المطبخ، والشاورات والمغاسل والتواليتات والجاكوزي وإكسسوارات وملحقات الحمّام.",
}


def apply_search_integrity(output):
    descriptions = 0
    for slug, distinction in DISTINCTIONS.items():
        page = output / slug / "index.html"
        html = page.read_text(encoding="utf-8")
        explicit_head = html.find("</head>")
        implicit_head = html.find('<div class="app"')
        boundary = explicit_head if explicit_head >= 0 else implicit_head
        matches = list(DESCRIPTION.finditer(html, 0, max(boundary, 0)))
        if len(matches) != 1:
            raise ValueError(f"Expected one description for {slug}")
        match, = matches
        if not unescape(match[2]).startswith(distinction):
            updated = html[:match.start(2)] + escape(distinction + " ", quote=True) + html[match.start(2):]
            page.write_text(updated, encoding="utf-8")
            descriptions += 1
    for slug, snippet in SHOPPING_SNIPPETS.items():
        page = output / slug / "index.html"
        html = page.read_text(encoding="utf-8")
        boundary = html.find("</head>")
        if boundary < 0:
            boundary = html.find('<div class="app"')
        matches = list(DESCRIPTION.finditer(html, 0, max(boundary, 0)))
        if len(matches) != 1:
            raise ValueError(f"Expected one description for {slug}")
        match, = matches
        if unescape(match[2]) != snippet:
            page.write_text(html[:match.start(2)] + escape(snippet, quote=True) + html[match.end(2):], encoding="utf-8")
            descriptions += 1
    descriptions += german_search_metadata(output)
    image_path = output / "product-images.xml"
    doc = ET.parse(image_path)
    root = doc.getroot()
    images, loc = f"{{{IMAGE}}}image", f"{{{IMAGE}}}loc"
    removed = 0
    for entry in root:
        seen = set()
        for img in list(entry.findall(images)):
            url = img.findtext(loc)
            if url and url in seen:
                entry.remove(img)
                removed += 1
            if url:
                seen.add(url)
    if removed:
        ET.register_namespace("", SITEMAP)
        ET.register_namespace("image", IMAGE)
        doc.write(image_path, encoding="utf-8", xml_declaration=True)
    return descriptions, removed

# Syrian buyer terminology for existing, owner-labelled German products.
# Write only the search description and structured product data; leave titles,
# visible product text, images, URLs, checkout, and all other pages unchanged.
GERMAN_SEARCH_SNIPPETS = {
    "shower-kron": "سيستم شاور كرون الألماني KRON، نظام دوش بمقابض دوّارة وثلاثة مخارج. روز غولد (Rose Gold)، ذهبي ورمادي. السعر $400.",
    "mixer-sets/german-brushed-gold": "طقم خلاطات حمام ألماني براش غولد (ذهبي مفرّش): خلاط بانيو وتواليت ومغسلة. تُباع القطع منفردة مع إضافات اختيارية.",
    "mixer-sets/german-gray": "طقم خلاطات حمام ألماني باللون الرمادي Gray: خلاط بانيو وتواليت ومغسلة. تُباع القطع منفردة مع إضافات اختيارية.",
    "german-brushed-gold-bath-mixer": "خلاط بانيو ألماني براش غولد (ذهبي مفرّش)، خلاط حمام جداري بمصبّ مسطّح ومقبض واحد. بار الدوش اختياري وغير مشمول.",
    "german-gray-bath-mixer": "خلاط بانيو ألماني رمادي Gray، خلاط حمام جداري بمصبّ مسطّح ومقبض واحد. بار الدوش الدبل يُطلب بشكل منفصل.",
    "german-brushed-gold-bidet-mixer": "خلاط تواليت ألماني براش غولد (ذهبي مفرّش)، جداري بمقبض مسطّح ومخرج للنبريش. طقم الشطّافة يُباع منفرداً.",
    "german-gray-bidet-mixer": "خلاط تواليت ألماني رمادي Gray، جداري بمقبض مسطّح ومخرج للنبريش. الشطّافة والقاعدة والنبريش إضافة منفصلة.",
    "german-brushed-gold-basin-mixer": "خلاط مغسلة حمام ألماني براش غولد (ذهبي مفرّش)، بمقبض ومصبّ مستقيمين. صبّاب POP-UP اختياري بسعر منفصل.",
    "german-gray-basin-mixer": "خلاط مغسلة ألماني رمادي Gray بمصبّ مستقيم وجسم متدرّج الحواف. صبّاب المغسلة POP-UP إضافة اختيارية.",
    "german-brushed-gold-bar": "بار دوش دبل ألماني براش غولد (ذهبي مفرّش)، رأس مطري مربّع وسماعة يدوية. يُباع منفرداً من دون خلاط البانيو.",
    "german-gray-bar": "بار شاور دبل ألماني رمادي Gray، مع طاسة مطرية مربّعة وسماعة يدوية. يُباع منفرداً؛ خلاط البانيو غير مشمول.",
    "cube-2-outlet-concealed-shower": "نظام دوش دفن ألماني Cube بمخرجين: طاسة مطرية مربّعة 30×30 سم وسماعة يدوية. الألوان رمادي، كروم، أسود، ذهبي مفرّش.",
    "cube-3-outlet-concealed-shower": "سيستم شاور دفن ألماني Cube بثلاثة مخارج: طاسة مربّعة 30×30 سم، سماعة يدوية ومصبّ سفلي. براش غولد، كروم، أسود، ذهبي ورمادي.",
    "sphere-2-outlet-concealed-shower": "نظام دش دفن ألماني Sphere بمخرجين: طاسة مطرية دائرية 30×30 سم وسماعة يدوية. براش غولد، رمادي، كروم وأسود.",
}


def german_search_metadata(output):
    import json
    from urllib.parse import urlencode
    count = 0
    for slug, snippet in GERMAN_SEARCH_SNIPPETS.items():
        page = output / slug / "index.html"
        html = page.read_text(encoding="utf-8")
        boundary = html.find("</head>")
        if boundary < 0:
            boundary = html.find('<div class="app"')
        head, body = html[:boundary], html[boundary:]
        if boundary < 0:
            raise ValueError(f"{slug}: missing storefront head")
        match, = DESCRIPTION.finditer(head)
        head = head[:match.start(2)] + escape(snippet, quote=True) + head[match.end(2):]
        if slug == "shower-kron":
            canonical = 'https://saad1910.com/shower-kron/'
            assert f'<link rel="canonical" href="{canonical}">' in head
            schema = re.compile(r'(<script\b[^>]*\bid="store-product-schema"[^>]*>)(.*?)(</script>)', re.S)
            m, = schema.finditer(head)
            product = json.loads(m[2])
            if product.get('@type') != 'Product' or product.get('url') != canonical or product.get('countryOfOrigin',{}).get('name') != 'Germany':
                raise ValueError('Unexpected KRON product metadata')
            record = json.loads((output / 'invitation-price-catalog.json').read_text(encoding='utf-8'))
            entry = record['catalog'][slug]
            panel, = re.findall(r'<section\b[^>]*\bid="shower-kron"[^>]*>.*?</section>', body, re.S)
            colors = {'ROSE GOLD': 'روز غولد', 'GOLD': 'ذهبي', 'GRAY': 'رمادي'}
            actual = set(re.findall(r'<button\b[^>]*\bdata-color="([^\"]+)"', panel))
            if actual != set(colors) or set(entry['prices']) != set(colors) or set(entry['images']) != set(colors):
                raise ValueError('KRON finish mismatch')
            # The product already displays the three finishes and supports the
            # existing ?color= share URLs. Use actual price/photo records,
            # and do not invent stock quantities or a pressure specification.
            group = {k:v for k,v in product.items() if k not in ('@type','sku','offers','color')}
            group.update({'@type':'ProductGroup','productGroupID':'shower-kron','variesBy':['https://schema.org/color'],
                          'alternateName':'نظام دوش كرون', 'hasVariant':[]})
            for finish, name in colors.items():
                image = entry['images'][finish]; price = entry['prices'][finish]
                if not (output / image.lstrip('/')).is_file() or 'cover' in image or not isinstance(price, (int,float)) or price <= 0:
                    raise ValueError(f'Invalid KRON price/photo for {finish}')
                link = canonical + '?' + urlencode({'color':finish})
                offer = {'@type':'Offer','url':link,'price':price,'priceCurrency':'USD'}
                seller=product.get('offers',{}).get('seller')
                if seller: offer['seller']=seller
                group['hasVariant'].append({'@type':'Product','@id':link+'#product','url':link,
                    'sku':slug+'-'+finish.lower().replace(' ','-'),'name':'سيستم شاور كرون · '+name,
                    'alternateName':'System Shower Kron · '+finish.title(),'color':name,
                    'countryOfOrigin':product['countryOfOrigin'],'image':'https://saad1910.com'+image,
                    'description':product['description'],'offers':offer})
            head = head[:m.start(2)] + json.dumps(group, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c') + head[m.end(2):]
        page.write_text(head + body, encoding='utf-8')
        count += 1
    return count
