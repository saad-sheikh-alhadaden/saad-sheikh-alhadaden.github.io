"""Publish kitchen accessories and mixer models."""
from html import escape
from pathlib import Path
import json
import re
from xml.etree import ElementTree as ET

from goccia_products import (BASE, CATALOG, SCHEMA, TEAM, breadcrumb, dump,
                             get_panel, personalize_head, replace_once, schema_tag)
from home_showcase import asset

MEDIA = Path(__file__).with_name("kitchen-new-media")
FINISHES = {
    "BRUSHED GOLD": ("ذهبي مفرّش", "linear-gradient(135deg,#9b7f4b,#ead9a2,#b59a60)"),
    "BLACK": ("أسود", "#222"),
    "POLISHED BLACK NICKEL": ("نيكل أسود مصقول", "linear-gradient(135deg,#17191c,#62666c,#24262b)"),
    "STANDARD": ("كما في الصورة", "#777"),
    "GRAY": ("رمادي", "#777"),
    "SATIN": ("ساتان", "linear-gradient(135deg,#7f7f7f,#c7c7c7,#969696)"),
    "CHROME": ("كروم", "linear-gradient(135deg,#70787d,#f2f4f4,#9ba2a8)"),
    "GOLD": ("ذهبي", "linear-gradient(135deg,#956017,#ffd277,#ad6c14)"),
    "ROSE GOLD": ("روز غولد", "linear-gradient(135deg,#9c5847,#ffc4a5,#a76350)"),
}
MODELS = (
    ("pot-filler", "حنفية غاز", "Pot Filler", "ملحقات المجلى", "kitchen-accessories",
     {"BRUSHED GOLD": 150, "BLACK": 150, "SATIN": 150},
     "حنفية مياه جدارية بتصميم جديد للمطبخ. ذراعها المفصلي بيمتد فوق الغاز لتعبّي الطنجرة بالمي وهي بمكانها، من دون ما تشيلها لعند المجلى. وبعد الاستخدام، بينطوي الذراع باتجاه الحيط ليترك مساحة الطبخ فاضية."),
    ("gro-cube-kitchen-faucet", "حنفية مجلى شك كيوب GRO", "GRO Cube Kitchen Faucet", "ملحقات المجلى", "kitchen-accessories",
     {"CHROME": 60},
     "حنفية مجلى كروم لامعة بتصميم كيوب، تجمع بين قاعدة مربّعة ورقبة مقوّسة ومقبض جانبي."),
    ("sr-deck-kitchen-faucet", "حنفية مجلى شك SR", "SR Deck-Mounted Drinking Water Faucet", "ملحقات المجلى", "kitchen-accessories",
     {"BRUSHED GOLD": 30, "CHROME": 20, "BLACK": 25, "GRAY": 30, "GOLD": 25, "ROSE GOLD": 25},
     "حنفية مجلى بتتركّب على سطح المجلى، بخط مياه واحد مخصّص للشرب. بتتوصل بفلتر المياه الموجود بالبيت أو بفلتر من الشركة."),
    ("sr-wall-kitchen-faucet", "حنفية مجلى جدارية SR", "SR Wall-Mounted Drinking Water Faucet", "ملحقات المجلى", "kitchen-accessories",
     {"BRUSHED GOLD": 30, "CHROME": 20, "BLACK": 25, "GRAY": 30, "GOLD": 25, "ROSE GOLD": 25},
     "حنفية مجلى بتتركّب عالحيط، بخط مياه واحد مخصّص للشرب. بتتوصل بفلتر المياه الموجود بالبيت أو بفلتر من الشركة."),
    ("foldable-sink-drying-rack", "رف تجفيف قابل للطي", "Foldable Drying Rack", "ملحقات المجلى", "kitchen-accessories",
     {"STANDARD": 15},
     "رفّ تجفيف يُفرد فوق حوض المجلى لتصفية الأكواب والأواني مباشرةً في الحوض. بعد الاستخدام، يُلفّ بسهولة ليبقى سطح العمل خاليًا."),
    ("sink-fruit-vegetable-basket", "سلة فواكه وخضراوات", "Fruit & Vegetable Basket", "ملحقات المجلى", "kitchen-accessories",
     {"STANDARD": 15},
     "سلة تستقرّ على حافتي المجلى لغسل الفواكه والخضراوات وتصفيتها في مكان واحد. تتسرّب المياه مباشرةً إلى الحوض، ويبقى سطح التحضير مرتّبًا."),
    ("kitchen-cutting-board", "لوح تقطيع", "Cutting Board", "ملحقات المجلى", "kitchen-accessories",
     {"STANDARD": 15},
     "لوح تقطيع بمقبض مدمج يسهّل نقله من سطح التحضير إلى المجلى. تصميم عملي للاستعمال اليومي، سهل الحمل والشطف بعد التقطيع."),
    ("cup-washer", "غسالة أكواب", "Cup Washer", "ملحقات المجلى", "kitchen-accessories",
     {"BLACK": 30},
     "بضغطة واحدة، تصل المياه إلى قاع الكوب وجوانبه. ضع الكوب مقلوباً على الشبك الدائري واضغط برفق، فتندفع المياه من خمس فتحات بزوايا مختلفة لشطفه في ثوانٍ. وتوجّه القاعدة المائلة مياه الشطف مباشرةً إلى حوض المجلى، من دون أن تتجمّع حولها."),
    ("kitchen-arc", "خلاط مجلى أرك", "Kitchen Mixer Arc", "خلاطات المجلى", "kitchen",
     {"CHROME": 45, "BLACK": 55, "GOLD": 65, "BRUSHED GOLD": 75, "GRAY": 75},
     "خلاط مجلى برقبة مرنة على شكل قوس، ورأس رشّ يساعدك توجّه المي وين ما بتحتاج داخل الحوض. ارتفاع الرقبة بيعطيك مساحة مريحة لغسل الأواني الكبيرة."),
    ("kitchen-3in1", "خلاط مجلى ثلاثي", "Kitchen Mixer 3 in 1", "خلاطات المجلى", "kitchen",
     {"CHROME": 50, "BLACK": 60, "GOLD": 70, "ROSE GOLD": 70, "GRAY": 75, "POLISHED BLACK NICKEL": 90},
     "خلاط مجلى 3in1 بخطوط هندسية وقاعدة مربّعة. يجمع مصبّه المرتفع مخرجين للمياه في رأس واحد، ويترك مساحة مريحة تحت الخلاط لتعبئة الأواني وغسلها."),
)
DEFAULT_COLORS = {"kitchen-arc": "GOLD", "kitchen-3in1": "POLISHED BLACK NICKEL", "sr-wall-kitchen-faucet": "BLACK"}
SR_CARD_LABELS = {"sr-deck-kitchen-faucet": "SR Deck Faucet", "sr-wall-kitchen-faucet": "SR Wall Faucet"}
UNVARIED_ACCESSORIES = {
    "foldable-sink-drying-rack": "Drying Rack",
    "sink-fruit-vegetable-basket": "Fruit Basket",
    "kitchen-cutting-board": "Cutting Board",
}
PHOTO_COUNTS = {"cup-washer": 1, "kitchen-arc": 1, "gro-cube-kitchen-faucet": 1,
                **dict.fromkeys((*SR_CARD_LABELS, *UNVARIED_ACCESSORIES), 1)}
COLLECTION_ROUTES = {"kitchen":"/kitchen-mixers/", "kitchen-accessories":"/kitchen-accessories/"}


def listing_card(route, title, model, image, price, color):
    return (f'<a class="hero mixer-product" href="{route}"><img width="790" height="988" '
            f'src="{image}" alt="{title} · {FINISHES[color][0]}" decoding="async" fetchpriority="high">'
            f'<div class="mixer-product-copy"><strong>{title}</strong> '
            f'<small><bdi lang="en" dir="ltr">{escape(model)}</bdi></small> <span dir="ltr">${price}</span></div></a>')


def cross_list_soap_dispenser(out):
    """Show the existing product in a second collection without duplicating its SKU."""
    slug = "deck-mount-soap-dispenser"
    route = f"/{slug}/"
    collection = "/kitchen-accessories/"
    products = json.loads((MEDIA.parent / "bathroom-accessories" / "products.json").read_text())
    product, = (item for item in products if item["slug"] == slug)
    price = min(option["price"] for option in product["reservoirs"])
    source = "/assets/" + product["finishes"]["CHROME"]
    if not (out / source[1:]).is_file() or not (out / slug / "index.html").is_file():
        raise ValueError(f"Existing soap dispenser or its cover is missing: {slug}")
    title = escape(product["ar"])
    card = (f'<a class="hero mixer-product" href="{route}"><img width="790" height="988" '
            f'src="{source}" alt="{title} · كروم" decoding="async" loading="lazy">'
            f'<div class="mixer-product-copy"><strong>{title}</strong> '
            f'<small><bdi lang="en" dir="ltr">Soap Dispenser</bdi></small> '
            f'<span dir="rtl">من <bdi dir="ltr">${price}</bdi></span></div></a>')
    path = out / collection.strip("/") / "index.html"
    html = path.read_text()
    if f'href="{route}"' in re.search(r'<div class="cabinet-gallery kitchen-accessory-products">.*?</section>',html,re.S)[0]:
        raise ValueError(f"Duplicate soap dispenser card in {collection}")
    html, count = re.subn(r'(<div class="cabinet-gallery kitchen-accessory-products">.*?)(</div></section>)',
                          lambda match: match[1]+card+match[2], html, count=1, flags=re.S)
    assert count == 1

    def append_to_collection(match):
        node = json.loads(match[2])
        if node.get("@type") != "CollectionPage" or node.get("url") != BASE + collection:
            return match[0]
        data = node["mainEntity"]
        items = data["itemListElement"]
        if any(item.get("url") == BASE + route for item in items):
            raise ValueError(f"Duplicate soap dispenser structured entry in {collection}")
        items.append({"@type": "ListItem", "position": len(items) + 1, "url": BASE + route})
        data["numberOfItems"] = len(items)
        return match[1] + dump(node) + match[3]

    path.write_text(SCHEMA.sub(append_to_collection, html))

def install_kitchen_new_products(out):
    template = (out / "goccia/index.html").read_text()
    original = get_panel(template, "goccia")
    old_catalog, = CATALOG.findall(template)
    catalog = (out / old_catalog.lstrip("/")).read_text()
    records, shares, indexed = {}, {}, []
    for slug, title, model, section, category, prices, description in MODELS:
        route, parent = f"/{slug}/", COLLECTION_ROUTES[category]
        dest = out / slug / "index.html"
        assert not dest.exists(), f"Duplicate product: {slug}"
        pictures = {}
        extension = "jpg" if slug in SR_CARD_LABELS or slug in UNVARIED_ACCESSORIES else "webp"
        for color in prices:
            names = [f'{slug}-{color.lower().replace(" ", "-")}-{i}.{extension}' for i in range(1, PHOTO_COUNTS.get(slug, 2) + 1)]
            pictures[color] = [asset(out, name, (MEDIA / name).read_bytes()) for name in names]
        default = DEFAULT_COLORS.get(slug, next(iter(prices)))
        cover, price = pictures[default][0], prices[default]
        records[slug] = {
            "category": category, "listOrder": 0.03 if slug == "kitchen-arc" else 0.02, "listPath": route,
            "listLabel": f"{title} · {model}", "name": f"{title} · {model}",
            "search": f"{section} {title} {model} {' '.join(prices)} {' '.join(FINISHES[c][0] for c in prices)}",
            "price": price, "prices": prices, "defaultColor": default,
            "images": {color: images[0] for color, images in pictures.items()},
            "favoriteKey": f"saad-{slug}-favorite",
        }
        if slug == "cup-washer":
            records[slug]["search"] += " غسالة كاسات غسالة كؤوس شطاف أكواب رشاش كاسات غاسل أكواب cup rinser glass rinser"
        if slug in UNVARIED_ACCESSORIES:
            records[slug]["colorLabels"] = {"STANDARD": "كما في الصورة"}
        shares[slug] = {"path":route,"title":f"{title} | {TEAM}","label":"مشاركة المنتج"}
        panel = re.sub(r'<section\b[^>]*>', f'<section id="{slug}">', original, count=1)
        panel = replace_once(panel, "خلاط مغسلة غوتشيا</h1>", f"{title}</h1>")
        panel = panel.replace("Goccia Basin Mixer", escape(model))
        panel = re.sub(r'<img\b[^>]*fetchpriority="high">', f'<img width="790" height="988" src="{cover}" '
                       f'alt="{title} · {FINISHES[default][0]}" decoding="async" fetchpriority="high">', panel, count=1)
        thumbnails = "".join(
            f'<button type="button" data-gallery-color="{color}" data-gallery-src="{path}" '
            f'data-width="790" data-height="988" aria-label="{title} · {FINISHES[color][0]} · {i}" '
            f'aria-pressed="{str(color==default and i==1).lower()}"{" hidden" if color!=default else ""}>'
            f'<img width="790" height="988" src="{path}" alt="" loading="lazy" decoding="async"></button>'
            for color,pics in pictures.items() for i,path in enumerate(pics,1))
        panel,n = re.subn(r'(<div class="product-gallery"[^>]*>).*?(</div>)',
                          lambda m:m[1]+thumbnails+m[2],panel,count=1,flags=re.S)
        assert n == 1
        swatches = "".join(
            f'<button type="button" class="goccia-swatch" data-color="{color}" style="--store-finish:{FINISHES[color][1]}" '
            f'aria-pressed="{str(color==default).lower()}"><span class="goccia-dot" aria-hidden="true"></span>'
            f'<bdi lang="en" dir="ltr">{color}</bdi></button>' for color in prices)
        panel,n = re.subn(r'(<div class="goccia-swatches"[^>]*>).*?(</div>)',
                          lambda m:m[1]+swatches+m[2],panel,count=1,flags=re.S)
        assert n == 1
        panel = panel.replace("الألوان المتاحة</p>",f"الألوان المتاحة ({len(prices)})</p>",1).replace("$60",f"${price}")
        if slug in SR_CARD_LABELS:
            def use_standard_finish_picker(match):
                buttons = match[1].replace('class="goccia-swatch"', 'class="option"')
                buttons = re.sub(r'<span class="goccia-dot"[^>]*></span>', '', buttons)
                return '<p>اختر اللون</p><div class="options" aria-label="الألوان">' + buttons + '</div>'
            panel, count = re.subn(
                r'<p class="goccia-finish-heading"[^>]*>.*?</p>\s*<div class="goccia-swatches"[^>]*>(.*?)</div>',
                use_standard_finish_picker, panel, count=1, flags=re.S)
            assert count == 1
        if slug in UNVARIED_ACCESSORIES:
            panel, count = re.subn(
                r'<p class="goccia-finish-heading"[^>]*>.*?</p>\s*<div class="goccia-swatches"[^>]*>(.*?)</div>',
                lambda match: '<div hidden>' + match[1] + '</div>', panel, count=1, flags=re.S)
            assert count == 1
        panel = re.sub(r'<p class="category">.*?</p>',f'<p class="category"><a href="{parent}">{section}</a></p>',panel,count=1,flags=re.S)
        panel = re.sub(r'<p class="product-description">.*?</p>',lambda _:f'<p class="product-description">{escape(description)}</p>',panel,count=1,flags=re.S)
        if slug == "cup-washer":
            product_specs = (
                '<div class="toilet-specifications"><h2>الاستخدام والتركيب</h2><dl>'
                '<dt>الاستخدام</dt><dd>عملية للأكواب الزجاجية وفناجين القهوة، ولشطف الرضّاعات وقوارير المشروبات ضيّقة الفوهة. الشطف لا يغني عن التعقيم.</dd>'
                '<dt>مكان التثبيت</dt><dd>تُثبَّت في الفتحة الإضافية على حافة المجلى، مثل فتحة موزّع الصابون أو حنفية الفلتر.</dd>'
                '<dt>توصيل المياه</dt><dd>تُوصَل من الأسفل بخرطوم مرن ووصلة ثلاثية (T) بخط الماء البارد أو الساخن.</dd>'
                '</dl></div>'
            )
            copy_end = f'<p class="product-description">{escape(description)}</p>'
            panel = replace_once(panel, copy_end, copy_end + product_specs)
            panel = re.sub(r'<div class="product-gallery"[^>]*>.*?</div>', '', panel, count=1, flags=re.S)
        panel = re.sub(r'<div class="warranty basin-warranty">.*?</div>',"",panel,count=1,flags=re.S)
        offers = ({"@type":"Offer","url":BASE+route,"price":price,"priceCurrency":"USD"}
                  if len(set(prices.values()))==1 else
                  {"@type":"AggregateOffer","lowPrice":min(prices.values()),"highPrice":max(prices.values()),
                   "offerCount":len(prices),"priceCurrency":"USD"})
        schema = schema_tag({"@type":"Product","url":BASE+route,"name":title,"alternateName":model,
            "description":description,"sku":slug, **({"color":list(prices)} if slug not in UNVARIED_ACCESSORIES else {}), "offers":offers,
            "image":[BASE+photo for pics in pictures.values() for photo in pics]})
        document = personalize_head(replace_once(template, original, panel), route, f"{title} | {TEAM}",
            description, schema.replace("<script type=", '<script id="store-product-schema" type=',1)
            +breadcrumb((section,parent),(title,route)),cover)
        document = re.sub(r'<script defer src="/assets/basin-section-return-[^"]+"></script>\s*','',document)
        dest.parent.mkdir()
        dest.write_text(document)
        indexed.append(route)
        card = listing_card(route,title,SR_CARD_LABELS.get(slug, UNVARIED_ACCESSORIES.get(slug, model)),cover,price,default)
        listing = out / parent.strip("/") / "index.html"
        html = listing.read_text()
        if category=="kitchen":
            panel = get_panel(html,"kitchen")
            marker = '<div class="cabinet-gallery">'
            assert panel.count(marker)==1
            html = replace_once(html,panel,panel.replace(marker,marker+card,1))
            def list_schema(m):
                node=json.loads(m[2])
                if node.get("@type")!="CollectionPage" or not isinstance(node.get("mainEntity"),dict):
                    return m[0]
                data=node["mainEntity"]
                if "itemListElement" not in data:
                    return m[0]
                items=data["itemListElement"]
                items.insert(0,{"@type":"ListItem","url":BASE+route})
                for position,item in enumerate(items,1):
                    item["position"]=position
                data["numberOfItems"]=len(items)
                return m[1]+dump(node)+m[3]
            html = SCHEMA.sub(list_schema,html)
        elif '<div class="cabinet-gallery kitchen-accessory-products">' in html:
            pattern = r'(<div class="cabinet-gallery kitchen-accessory-products">.*?)(</div></section>)'
            # Match the gallery close specifically; cards contain inner copy divs.
            html, count = re.subn(pattern, lambda m: m[1]+card+m[2], html, count=1, flags=re.S)
            assert count == 1
            def append_accessory(m):
                node = json.loads(m[2])
                if node.get("@type") != "CollectionPage" or node.get("url") != BASE+parent:
                    return m[0]
                data = node["mainEntity"]
                items = data["itemListElement"]
                items.append({"@type":"ListItem","position":len(items)+1,"url":BASE+route})
                data["numberOfItems"] = len(items)
                return m[1]+dump(node)+m[3]
            html = SCHEMA.sub(append_accessory, html)
        else:
            intro = ('<p class="catalog-intro">اكتشف ملحقات تسهّل الاستخدام اليومي بالمطبخ، '
                     'من حنفية تعبئة الطناجر فوق الغاز إلى إضافات المجلى.</p>')
            html = replace_once(html,'<p>الموديلات قريباً.</p></div></section>',
                '</div>'+intro+'<div class="cabinet-gallery kitchen-accessory-products">'+card+'</div></section>')
            html = re.sub(r'<meta name="robots" content="noindex,follow">\n?', "", html,count=1)
            html = html.replace("ملحقات المجلى في متجر سعد. الموديلات قريباً.",
                                "ملحقات المجلى من SAAD، منها حنفية مياه جدارية بذراع قابل للطي لتعبئة الطناجر فوق الغاز.")
            html = html.replace("</head>",schema_tag({"@type":"CollectionPage","url":BASE+parent,"name":section,
                "mainEntity":{"@type":"ItemList","numberOfItems":1,
                    "itemListElement":[{"@type":"ListItem","position":1,"url":BASE+route}]}})+"</head>",1)
            indexed.append(parent)
        listing.write_text(html)

    cross_list_soap_dispenser(out)

    catalog = replace_once(catalog,"const products = {","const products = {"+
        "".join(f'\n  "{slug}": {dump(record)},' for slug,record in records.items()))
    # Keep normal section returns on direct visits, even with no same-tab history.
    accessory_slugs = [slug for slug, _, _, _, category, _, _ in MODELS if category == "kitchen-accessories"]
    catalog = replace_once(catalog,'  back.hidden = active === "home";',
        '  back.hidden = active === "home";\n'
        f'  if ({dump(accessory_slugs)}.includes(active)) back.href = "/kitchen-accessories/";\n'
        '  if (active === "kitchen-3in1" || active === "kitchen-arc") back.href = "/kitchen-mixers/";\n'
        '  if (location.pathname === "/kitchen-accessories/" && active === "collections") back.href = "/collections/";')
    updated = asset(out,"storefront-catalog.js",catalog.encode())
    share_entries = escape(dump(shares)[1:-1],quote=True)
    for page in out.rglob("index.html"):
        html = page.read_text()
        if old_catalog in html:
            page.write_text(html.replace(old_catalog,updated)
                            .replace('data-share-pages="{','data-share-pages="{'+share_entries+',',1))
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap=out/"sitemap.xml"
    tree=ET.parse(sitemap)
    for route in indexed:
        ET.SubElement(ET.SubElement(tree.getroot(),f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+route
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
