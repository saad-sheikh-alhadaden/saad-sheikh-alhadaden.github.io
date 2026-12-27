"""Extend the packaged storefront using the existing floor toilet detail layout."""

from hashlib import sha256
from itertools import groupby
from html import escape
import json
from pathlib import Path
import re
from shutil import copyfile

from home_showcase import asset

SOFA = "floor-toilet-sofa"
SOFA_WHITE_AR = "كرسي أرضي كيندر أبيض"
SOFA_WHITE_EN = "Floor Toilet Kinder White"
SOFA_2027_DESCRIPTION = "تصميم فاخر 2027 بنظام دفع من دون كهرباء. بكبسة زر، تضخّ المضخّة المدمجة المياه من الخزان السفلي إلى الحوض من دون توصيل كهربائي. ويأتي الحوض بنظام Rimless من دون حافة داخلية، ما يسهّل التنظيف ويقلّل أماكن تراكم الأوساخ. الغطاء مصنوع من الميلامين المقاوم للكسر."
HOST = "https://saad1910.com"
BATHROOM_ACCESSORIES = "bathroom-accessories"
BATHROOM_FITTINGS = "bathroom-fittings"
BATHROOM_MIRRORS = "bathroom-mirrors"
DOUBLE_SHOWER_BARS = ("shower-bar-double-cube", "shower-bar-double-round")
JACUZZI_GROUP = "jacuzzis-bathtubs"
JACUZZI_SOURCE = Path(__file__).with_name(JACUZZI_GROUP)


def jacuzzi_styles(output):
    return asset(output, "jacuzzi-layout.css", (JACUZZI_SOURCE / "layout.css").read_bytes())
COLORS = {"GOLD & GLOSSY BLACK": "دهبي وأسود لامع", "Granit Shiny": "غرانيت لامع", "MATT BLACK": "أسود مت", "IVORE": "بيج عاجي", "GLOSSY BLACK & GOLD": "أسود لامع ودهبي", "GLOSSY BLACK": "أسود لامع", "BLUE": "أزرق", "RED": "أحمر", "YELLOW": "أصفر", "ROSE GOLD": "روز غولد", "BLACK & GOLD": "أسود ودهبي", "GOLD & BLACK": "دهبي وأسود", "WHITE & GOLD": "أبيض ودهبي", "CHROME": "كروم", "PINK": "زهري", "WHITE": "أبيض", "GRAY": "رمادي", "BLACK": "أسود", "GOLD": "دهبي", "BRUSHED GOLD": "دهبي براش"}


def bilingual_card_name(ar, en):
    return (f'<strong lang="ar" dir="rtl">{escape(ar)}</strong>'
            f'<small lang="en" dir="ltr">{escape(en)}</small>')


def catalog_card(path, image, title, name, price):
    return (f'<a class="hero mixer-product" href="{path}">'
            f'<img src="{image}" alt="{escape(title)}" width="790" height="988" loading="lazy" decoding="async">'
            f'<div class="mixer-product-copy">{name}{price}</div></a>')


def add_stand_toilets(output):
    source = Path(__file__).parent / "stand-toilets"
    products = json.loads((source / "products.json").read_text())
    wall_source = source.parent / "wall-toilets"
    wall_products = json.loads((wall_source / "products.json").read_text())
    porcelain_source = source.parent / "porcelain"
    porcelain_products = json.loads((porcelain_source / "products.json").read_text())
    accessory_source = source.parent / BATHROOM_ACCESSORIES
    accessory_products = json.loads((accessory_source / "products.json").read_text())
    fitting_source = source.parent / BATHROOM_FITTINGS
    fitting_products = json.loads((fitting_source / "products.json").read_text())
    mirror_source = source.parent / BATHROOM_MIRRORS
    mirror_products = json.loads((mirror_source / "products.json").read_text())
    matching_products = {p["slug"]: p for p in [*products, *wall_products, *porcelain_products, *fitting_products]}
    color_trio = {"wall-toilet-blue", "wall-toilet-red", "wall-toilet-yellow"}
    bubbles = [item for item in wall_products if item["slug"].startswith("wall-toilet-bubbles-")]
    italian_colors = [item for item in wall_products if item["slug"] in color_trio]
    st_models = [item for item in wall_products if item["slug"].startswith("wall-toilet-st-")]
    milano_models = [item for item in wall_products if item["slug"] in {"wall-toilet-milano-1w", "wall-toilet-milano-1b"}]
    stone_veneer_models = [item for item in wall_products if item["slug"].startswith("wall-toilet-stone-veneer-")]
    marble_finishes = [
        item for item in wall_products
        if item["slug"] in {"wall-toilet-nero-marquina", "wall-toilet-statuario"}
    ]
    nero_models = [item for item in wall_products if item["slug"] in {"wall-toilet-nero-7", "wall-toilet-nero-9"}]
    white_models = [item for item in wall_products if item["slug"] in {"wall-toilet-round", "wall-toilet-cube"}]
    cube_finishes = [item for item in wall_products if item["slug"].startswith("wall-toilet-cube-")]
    variants_by_slug = {
        item["slug"]: family
        for family in (st_models, bubbles, italian_colors, milano_models, stone_veneer_models,
                       marble_finishes, nero_models, white_models, cube_finishes)
        for item in family
    }
    card_rows = {slug: "italian" for slug in color_trio}
    card_rows.update({item["slug"]: "bubbles" for item in bubbles if item["color"] in {"CHROME", "GOLD", "ROSE GOLD"}})
    card_rows.update({item["slug"]: "cube-finishes" for item in cube_finishes})
    card_rows.update({
        slug: "round-finishes"
        for slug in ("wall-toilet-round-matt-black", "wall-toilet-round-gray", "wall-toilet-round-ivore")
    })
    black_bubbles = "wall-toilet-bubbles-g01-02"
    signature_revision = sha256((wall_source / f"{black_bubbles}.webp").read_bytes()).hexdigest()[:12]

    def image_url(slug):
        if slug == black_bubbles:
            return f"/assets/{slug}-{signature_revision}.webp"
        return f"/assets/{slug}.webp"

    wall_cards = []
    porcelain_cards = []
    porcelain_bundle_cards = []
    accessory_cards = []
    fitting_product_cards = []
    mirror_cards = []
    template = (output / SOFA / "index.html").read_text()
    section_pattern = re.compile(r'<section id="floor-toilet-sofa".*?</section>', re.S)
    detail = section_pattern.search(template)[0]
    detail = detail.replace('class="product-title-row"', 'class="product-title-row toilet-product-title"')
    description = re.search(r'<p class="product-description">(.*?)</p>', detail)[1]
    header, body = template.split('<div class="app">', 1)
    schema_pattern = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)')
    original_schema = json.loads(schema_pattern.search(header)[2])
    cards, searches, favorites, shares, catalog, urls, images = [], [], [], [], [], [], []

    features = ('<p class="toilet-features">غطاء من الميلامين مقاوم للكسر، ونظام شطف بلا حواف داخلية '
                '(<bdi>Rimless</bdi>) بتقنية مضادّة للبكتيريا يسهّل التنظيف اليومي.</p>'
                '<div class="toilet-warranty"><strong>كفالة ثبات اللون</strong><span>خمس سنوات</span></div>')

    bidet_extra = 15
    # Owner approved the two white Round/Cube models only.
    extra_bidet_models = {"wall-toilet-round", "wall-toilet-cube"}

    def size_and_options(size, internal_bidet=False, unit="cm"):
        markup = f'<p class="toilet-size" lang="en" dir="ltr"><strong>Size:</strong> {escape(size)} {unit}</p>'
        if internal_bidet:
            markup += ('<label class="toilet-bidet"><img src="/assets/internal-bidet.webp" '
                       'width="64" height="64" alt=""><span>إضافة شطّاف داخلي</span>'
                       f'<bdi>+${bidet_extra}</bdi><input type="checkbox" data-internal-bidet></label>')
        return markup

    entries = [(p, "stand-toilets", source, cards) for p in products]
    entries.extend((p, "wall-toilets", wall_source, wall_cards) for p in wall_products)
    entries.extend((p, "porcelain", porcelain_source, porcelain_bundle_cards if p.get("bundle") else porcelain_cards)
                   for p in porcelain_products)
    entries.extend((p, BATHROOM_ACCESSORIES, accessory_source, accessory_cards) for p in accessory_products)
    entries.extend((p, BATHROOM_FITTINGS, fitting_source, fitting_product_cards) for p in fitting_products)
    entries.extend((p, BATHROOM_MIRRORS, mirror_source, mirror_cards) for p in mirror_products)
    jacuzzis = json.loads((JACUZZI_SOURCE / "products.json").read_text())
    entries.extend((p, JACUZZI_GROUP, JACUZZI_SOURCE, []) for p in jacuzzis)
    for p, category, image_dir, category_cards in entries:
        slug, ar, en, color, price = (p[key] for key in ("slug", "ar", "en", "color", "price"))
        internal_bidet = p.get("internal_bidet") or slug in extra_bidet_models
        color_label = ("أسود وأبيض" if category == JACUZZI_GROUP and color == "BLACK AND WHITE"
                       else "قياسي" if color == "STANDARD" else color if p.get("bundle") else COLORS[color])
        title = f"{en} — {ar}"
        path = f"/{slug}/"
        finish_images = {finish: f"/assets/{filename}" for finish, filename in p.get("finishes", {}).items()}
        cover_file = p.get("cover")
        image = finish_images.get(color, f"/assets/{cover_file}" if cover_file else image_url(slug))
        cover = finish_images[p["cover_finish"]] if "cover_finish" in p else image
        if not finish_images:
            copyfile(image_dir / (cover_file or slug + ".webp"), output / image.lstrip("/"))
        for filename in p.get("finishes", {}).values():
            copyfile(image_dir / filename, output / "assets" / filename)
        reservoirs = p.get("reservoirs", [])
        finish_prices = p.get("finish_prices", {})
        size_prices = p.get("size_prices", {})
        default_size = p.get("default_size")
        variant_prices = ([option["price"] for option in reservoirs]
                          or [amount for prices in size_prices.values() for amount in prices.values()]
                          or list(finish_prices.values()))
        for reservoir in reservoirs:
            filename = reservoir["image"]
            copyfile(image_dir / filename, output / "assets" / filename)
        photos = [image]
        for filename in p.get("gallery", []):
            photo = f"/assets/{filename}"
            photo_source = source if p.get("bundle") and filename.endswith("-set.webp") else image_dir
            copyfile(photo_source / filename, output / photo.lstrip("/"))
            photos.append(photo)
        if slug == "floor-toilet-kinder-black" and p.get("card_cover"):
            cover = f'/assets/{p["card_cover"]}'
            if cover not in photos:
                raise ValueError(f"Card cover must match a gallery photo: {slug}")
        schema_photos = list(finish_images.values()) or photos
        if "cover_finish" in p:
            schema_photos = [cover, *(photo for photo in schema_photos if photo != cover)]
        schema = dict(original_schema, name=title, description=p["description"],
                      sku=slug, url=HOST + path, image=[HOST + photo for photo in schema_photos],
                      color=list(finish_images) or [color],
                      offers=dict(original_schema["offers"], price=price, url=HOST + path))
        if color == "STANDARD":
            del schema["color"]
        if variant_prices:
            schema["offers"] = {
                "@type": "AggregateOffer", "priceCurrency": "USD", "url": HOST + path,
                "lowPrice": min(variant_prices),
                "highPrice": max(variant_prices),
            }
        head = schema_pattern.sub(lambda m: m[1] + json.dumps(schema, ensure_ascii=False) + m[3], header, count=1)

        def personalize(fragment, photo=image):
            branded = (fragment.replace(description, escape(p["description"]))
                       .replace("تواليت أرضي كنباية — Floor toilet sofa", escape(title))
                       .replace("/assets/floor-toilet-sofa-white-01.webp", photo))
            return re.sub(r"(?<![a-z0-9-])floor-toilet-sofa(?![a-z0-9-])", slug, branded)

        panel = re.sub(r'<button type="button" data-gallery-src="[^"]+-0[234]\.webp".*?</button>', '', detail)
        photo_label = "باللون " + color_label if color != "STANDARD" else ""
        panel = personalize(panel).replace("WHITE", color).replace("باللون أبيض", photo_label)
        panel = panel.replace('data-screen-heading>تواليت أرضي كنباية', 'data-screen-heading lang="ar" dir="rtl">' + escape(ar))
        panel = panel.replace('dir="auto">Floor toilet sofa', 'lang="en" dir="ltr">' + escape(en)).replace("$250", f"${price}")
        if finish_images:
            panel = re.sub(r'<div class="product-gallery">.*?</div>', '', panel, count=1)
            buttons = "".join(
                f'<button class="option" type="button" data-color="{escape(finish)}" '
                f'aria-pressed="{str(finish == color).lower()}"><bdi>{escape(finish)}</bdi></button>'
                for finish in finish_images
            )
            panel = re.sub(
                r'<div class="options"[^>]*>.*?</div>',
                lambda _: '<div class="options" aria-label="الألوان المتوفرة">' + buttons + '</div>',
                panel, count=1,
            )
        elif len(photos) > 1:
            buttons = []
            for index, photo in enumerate(photos, 1):
                label = escape(f"{title} · {index}", quote=True)
                selected = "true" if index == 1 else "false"
                buttons.append(
                    f'<button type="button" data-gallery-src="{photo}" data-width="790" data-height="988" '
                    f'aria-label="{label}" aria-pressed="{selected}">'
                    f'<img src="{photo}" alt="" width="52" height="65" loading="lazy" decoding="async"></button>'
                )
            gallery = '<div class="product-gallery">' + "".join(buttons) + "</div>"
            panel = re.sub(r'<div class="product-gallery">.*?</div>', lambda _: gallery, panel, count=1)
        if slug in variants_by_slug:
            group_model_options = p in nero_models or p in white_models
            group_options = (
                group_model_options or p in milano_models or p in stone_veneer_models
                or p in marble_finishes or p in cube_finishes
            )
            swatches = []
            thumbnails = []
            for variant in variants_by_slug[slug]:
                current = ' aria-current="page"' if variant["slug"] == slug else ""
                label = escape(COLORS[variant["color"]])
                if variant in st_models:
                    code = variant["en"].split()[-1]
                    finish = variant["ar"].removeprefix("تواليت معلق ")
                    label = f'<bdi>{escape(code)}</bdi> {escape(finish)}'
                if group_model_options:
                    label = escape(variant["ar"].removeprefix("تواليت معلق "))
                if not group_options:
                    thumbnails.append(
                        f'<a href="/{variant["slug"]}/" aria-label="{escape(variant["en"])}"{current}>'
                        f'<img src="{image_url(variant["slug"])}" alt="{escape(variant["ar"])}" width="52" height="65"></a>'
                    )
                swatches.append(
                    f'<a href="/{variant["slug"]}/" data-finish="{variant["color"]}"{current}>'
                    f'<span>{label}</span></a>' 
                )
            if thumbnails:
                strip = '<nav class="toilet-thumbnails" aria-label="صور الموديلات">' + "".join(thumbnails) + '</nav>'
                panel = re.sub(
                    r'<div class="product-gallery">.*?</div>',
                    lambda match: match[0] + strip if len(photos) > 1 else strip,
                    panel,
                    count=1,
                )
            picker_label = "الموديلات المتوفّرة" if group_model_options else "الألوان المتوفّرة"
            picker_class = "wall-variant-colors wall-variant-models" if group_model_options else "wall-variant-colors"
            picker = f'<nav class="{picker_class}" aria-label="{picker_label}">' + "".join(swatches) + '</nav>'
            if group_options:
                picker = (
                    f'<div class="toilet-color-group"><span>{picker_label}</span>'
                    f'{picker}</div>'
                )
            panel = re.sub(r'<div class="options"[^>]*>.*?</div>', lambda _: picker, panel, count=1)
        if p.get("origin") == "Italy":
            origin_badge = ('<p class="origin" dir="ltr" lang="en">Made in Italy</p>'
                            '<img class="milano-brand" src="/assets/milano-italy-bronze-01dae327f89e.webp" '
                            'alt="Milano Italy" width="679" height="328">')
            panel = panel.replace('<p class="price-tag"', origin_badge + '<p class="price-tag"', 1)
        if category == "wall-toilets":
            panel = panel.replace('/#stand-toilets">تواليتات أرضية', '/#wall-toilets">تواليتات معلقة')
        if category == "porcelain":
            panel = panel.replace('/#stand-toilets">تواليتات أرضية', '/porcelain/">مغاسل بورسلان')
            panel = panel.replace(' data-toilet-chair', '')
        if category == BATHROOM_ACCESSORIES:
            panel = panel.replace('/#stand-toilets">تواليتات أرضية', '/#bathroom-accessories">إكسسوار الحمام')
            panel = panel.replace(' data-toilet-chair', '')
        if category == BATHROOM_FITTINGS:
            panel = panel.replace('/#stand-toilets">تواليتات أرضية', '/#bathroom-fittings">ملحقات الحمام')
            panel = panel.replace(' data-toilet-chair', '')
        if slug in DOUBLE_SHOWER_BARS:
            panel = panel.replace(f'id="{slug}"', f'id="{slug}" data-double-shower-bar', 1)
        if included := p.get("included_accessory"):
            filename = included["image"]
            copyfile(image_dir / filename, output / "assets" / filename)
            accessory_note = (
                '<aside class="product-included" aria-label="ملحق مرفق مع المنتج">'
                f'<img src="/assets/{escape(filename, quote=True)}" alt="" width="320" height="320" '
                'loading="lazy" decoding="async">'
                f'<div><strong>{escape(included["name"])}</strong>'
                '<span>مرفقة مجانًا مع الصباب</span>'
                f'<p>{escape(included["description"])}</p></div></aside>'
            )
            panel = re.sub(r'<p class="product-description">.*?</p>',
                           lambda m: m[0] + accessory_note, panel, count=1, flags=re.S)
        if category == BATHROOM_MIRRORS:
            panel = panel.replace('/#stand-toilets">تواليتات أرضية', '/#bathroom-mirrors">مرايا')
            panel = panel.replace(' data-toilet-chair', '')
            if color == "STANDARD":
                panel = re.sub(r'<div class="options"[^>]*>.*?</div>', '', panel, count=1)
        if category == JACUZZI_GROUP:
            panel = panel.replace('/#stand-toilets">تواليتات أرضية', '/jacuzzis-bathtubs/">جاكوزي وأحواض استحمام')
            panel = panel.replace(' data-toilet-chair', ' data-jacuzzi-product')
            panel = re.sub(r'<div class="options"[^>]*>.*?</div>', '', panel, count=1)
            panel = re.sub(
                r'<p class="price-tag"[^>]*>.*?</p>',
                lambda price_tag: ('<div class="jacuzzi-price" data-featured-unit-price aria-live="polite">'
                                   '<span>سعر القطعة</span>'
                                   + price_tag[0].replace(f'${price}</p>', f'${price:,}</p>') + '</div>'),
                panel, count=1,
            )
            title_tag = '<title>'
            assert head.count(title_tag) == 1
            head = head.replace(title_tag, f'<link rel="stylesheet" href="{jacuzzi_styles(output)}">{title_tag}', 1)
        size_unit = "CM" if category == JACUZZI_GROUP else "cm"
        if size_prices:
            sizes = "".join(
                f'<button class="option" type="button" data-diameter="{size}" data-size-label="{size} {size_unit}" '
                f'aria-pressed="{str(size == default_size).lower()}"><bdi>{size} {size_unit}</bdi></button>'
                for size in size_prices
            )
            picker = (
                '<fieldset class="product-size-picker"><legend>المقاس '
                f'<bdi data-selected-diameter>{default_size} {size_unit}</bdi></legend>'
                f'<div class="options">{sizes}</div></fieldset>'
            )
            if category == JACUZZI_GROUP:
                picker = picker.replace('product-size-picker', 'product-size-picker built-in-bath-size-picker')
                picker = picker.replace('<legend>المقاس ', '<legend><bdi lang="en" dir="ltr">Size:</bdi> ')
                panel = panel.replace('<div class="jacuzzi-price"', picker + '<div class="jacuzzi-price"', 1)
            else:
                panel = panel.replace('<p class="price-tag"', picker + '<p class="price-tag"', 1)
        if reservoirs:
            choices_markup = []
            for index, reservoir in enumerate(reservoirs):
                checked = " checked" if index == 0 else ""
                label = escape(reservoir["label"])
                filename = escape(reservoir["image"], quote=True)
                key = escape(reservoir["key"], quote=True)
                choices_markup.append(
                    f'<label class="reservoir-choice"><input type="radio" name="{slug}-reservoir" '
                    f'data-reservoir value="{key}"{checked}>'
                    f'<img src="/assets/{filename}" width="320" height="320" alt="">'
                    f'<span>{label}</span><bdi dir="ltr">${reservoir["price"]}</bdi>'
                    '<span class="reservoir-check" aria-hidden="true">✓</span></label>'
                )
            picker = ('<fieldset class="reservoir-picker"><legend>العبوة تحت الحوض</legend>'
                      '<div class="reservoir-options">' + "".join(choices_markup) + '</div></fieldset>')
            panel = panel.replace('<p class="price-tag"', picker + '<p class="price-tag"', 1)
        specs = ""
        jacuzzi_details = ""
        if category == BATHROOM_MIRRORS:
            specs = size_and_options(p["size"])
        elif category not in {BATHROOM_ACCESSORIES, BATHROOM_FITTINGS}:
            specs = size_and_options(p["size"], internal_bidet, size_unit) if p.get("size") else ""
            if category == JACUZZI_GROUP:
                specs = specs.replace('class="toilet-size"', 'class="toilet-size jacuzzi-size"', 1)
                if color != "STANDARD":
                    specs += f'<p class="jacuzzi-color">اللون <bdi lang="en" dir="ltr">{escape(color)}</bdi></p>'
            if category == JACUZZI_GROUP and p.get("orientation"):
                jacuzzi_details += '<div class="toilet-specifications"><dl>' + "".join(
                    f'<dt lang="en" dir="ltr">{escape(label)}</dt><dd>{escape(value)}</dd>'
                    for label, value in p["orientation"].items()
                ) + '</dl></div>'
            if "specifications" in p:
                specification_list = '<div class="toilet-specifications"><h2>المواصفات</h2><dl>' + "".join(
                    f'<dt>{escape(label)}</dt><dd>{escape(value)}</dd>'
                    for label, value in p["specifications"].items()
                ) + '</dl></div>'
                if category == JACUZZI_GROUP:
                    jacuzzi_details += specification_list
                else:
                    specs += specification_list
            elif category == "porcelain":
                specs += f'<p>اللون <bdi lang="en" dir="ltr">{escape(color)}</bdi></p>'
            else:
                specs = ('' if p.get("bundle") or category == "wall-toilets" else features) + specs
        if category == JACUZZI_GROUP and p.get("origin") == "China":
            jacuzzi_details += '<p class="jacuzzi-origin" lang="en" dir="ltr">MADE IN CHINA</p>'
        if p.get("bundle"):
            specs += '<p class="toilet-features"><strong>يُباع كطقم فقط:</strong> كرسي أرضي ومغسلة معلّقة.</p>'
            panel = panel.replace("أضف إلى السلة", "أضف الطقم إلى السلة", 1)
        panel = panel.replace('<div class="qty">', specs + '<div class="qty">', 1)
        if category == JACUZZI_GROUP:
            summary_pattern = re.compile(r'<div class="product-summary"><p class="product-description"[^>]*>[^<]*</p></div>')
            summary, = summary_pattern.findall(panel)
            panel = summary_pattern.sub('', panel, count=1)
            panel, moved = re.subn(r'(<button\b[^>]*\bdata-add-cart[^>]*>.*?</button>)',
                                   lambda button: button[0] + '\n            ' + summary + jacuzzi_details, panel, count=1, flags=re.S)
            if moved != 1:
                raise ValueError(f"Missing purchase action for {slug}")
        if "matching_product" in p:
            match = matching_products[p["matching_product"]]
            match_slug = match["slug"]
            fitting_match = category == BATHROOM_FITTINGS
            match_finish = match.get("cover_finish", match["color"])
            match_image = match["finishes"][match_finish] if fitting_match else None
            match_photo = f"/assets/{match_image}" if match_image else image_url(match_slug)
            match_label = "قطعة متوافقة" if fitting_match else "من نفس الطقم"
            match_name = escape(match["ar"])
            if fitting_match:
                prices = match.get("finish_prices")
                price_label = "من " if prices and len(set(prices.values())) > 1 else ""
                match_price = min(prices.values()) if prices else match["price"]
                match_detail = f'<span>{price_label}<bdi dir="ltr">${match_price}</bdi></span>'
            else:
                if not p.get("bundle"):
                    match_name += f' <bdi>{escape(match["en"].split()[-1])}</bdi>' 
                match_detail = ""
            match_href = f"/{match_slug}/"
            match_origin = ""
            if p.get("bundle"):
                match_href += f"?pairFrom={slug}"
                match_origin = f' data-paired-model="{escape(match_slug, quote=True)}"'
            match_card = (
                f'<a class="toilet-matching-product" href="{escape(match_href, quote=True)}"{match_origin}>'
                f'<img src="{match_photo}" alt="" width="790" height="988" loading="lazy" decoding="async">'
                f'<span class="toilet-matching-copy"><small>{match_label}</small>'
                f'<strong>{match_name}</strong>{match_detail}'
                '<span class="toilet-matching-view">شوف القطعة <span aria-hidden="true">‹</span></span></span></a>'
            )
            if fitting_match:
                panel = panel.replace('<div class="qty">', match_card + '<div class="qty">', 1)
            else:
                panel, count = re.subn(
                    r'<div class="qty">.*?<button\b[^>]*\bdata-add-cart\b[^>]*>.*?</button>',
                    lambda m: '<div class="toilet-paired-actions"><div class="toilet-order-actions">'
                    + m[0] + '</div>' + match_card + '</div>',
                    panel, count=1, flags=re.S,
                )
                assert count == 1, slug
        if category == "wall-toilets":
            # Keep choices and size above ordering; put description and warranty
            # after the purchase controls, also when the wall basin is paired.
            summary_pattern = re.compile(r'<div class="product-summary"><p class="product-description"[^>]*>[^<]*</p></div>')
            summary, = summary_pattern.findall(panel)
            panel = summary_pattern.sub('', panel, count=1)
            purchase_end = (r'(<div class="toilet-paired-actions">.*?</a></div>)'
                            if "matching_product" in p else
                            r'(<button\b[^>]*\bdata-add-cart[^>]*>.*?</button>)')
            panel, moved = re.subn(purchase_end, lambda m: m[0] + '\n            ' + summary + features,
                                   panel, count=1, flags=re.S)
            if moved != 1:
                raise ValueError(f"Missing wall toilet purchase action for {slug}")
        page = personalize(head, cover) + '<div class="app">' + section_pattern.sub(lambda _: panel, body, count=1)
        dest = output / slug
        dest.mkdir(exist_ok=True)
        (dest / "index.html").write_text(page)
        if slug == "floor-toilet-kinder-black" or category in {"wall-toilets", BATHROOM_ACCESSORIES, BATHROOM_FITTINGS, BATHROOM_MIRRORS}:
            card_name = bilingual_card_name(ar, en)
        elif p.get("bundle"):
            card_name = bilingual_card_name(ar, en) + f'<small><bdi lang="en" dir="ltr">{escape(color)}</bdi> · يُباع كطقم</small>'
        elif category == "porcelain":
            card_name = (
                f'<strong>{escape(ar)}</strong><bdi class="basin-model-code" lang="en" dir="ltr">{escape(en)}</bdi>'
                f'<small><bdi lang="en" dir="ltr">{escape(p["size"])} cm</bdi>'
                f' · <bdi lang="en" dir="ltr">{escape(color)}</bdi></small>'
            )
        else:
            card_name = f'<strong dir="ltr">{escape(en)}</strong><small>{escape(ar)}</small>'
        card_price = f'<span dir="ltr">${price}</span>'
        if variant_prices:
            card_price = f'<span dir="rtl">من <bdi dir="ltr">${min(variant_prices)}</bdi></span>'
        category_cards.append(catalog_card(path, cover, title, card_name, card_price))
        searches.append(f'<a href="{path}" data-search-product="{slug}" hidden>{escape(title)}</a>')
        favorites.append(f'<a href="{path}" data-saved="{slug}" hidden>{escape(title)}</a>')
        share = {slug: {"path": path, "title": title + " | شركة سعد شيخ الحدادين", "label": "مشاركة المنتج"}}
        shares.append(escape(json.dumps(share, ensure_ascii=False, separators=(",", ":"))[1:-1]))
        product = dict(name=title, search=f"{title} {color} {color_label} {price}", price=price,
                       category=category, defaultColor=color,
                       colorLabels={finish: (color_label if finish == color else COLORS[finish])
                                    for finish in (finish_images or {color: image})},
                       images=finish_images or {color: image}, favoriteKey="saad-saved-" + slug)
        if p.get("bundle"):
            product.update(bundleId=p["bundle"], bundleName=p["bundle_name"])
        if internal_bidet:
            option = color + "-BIDET"
            product["prices"] = {option: price + bidet_extra}
            product["images"][option] = image
            product["colorLabels"][option] = COLORS[color] + " · مع شطّاف داخلي"
        if finish_prices:
            product["prices"] = finish_prices
        if size_prices:
            product["defaultDiameter"] = default_size
            product["prices"] = {}
            for size, prices in size_prices.items():
                for finish, amount in prices.items():
                    option = f"{finish} / {size} cm"
                    product["prices"][option] = amount
                    product["images"][option] = finish_images.get(finish, image)
                    product["colorLabels"][option] = f"{COLORS[finish]} · {size} سم"
        if reservoirs:
            product["prices"] = {}
            product["images"] = dict(finish_images)
            for finish, photo in finish_images.items():
                for reservoir in reservoirs:
                    option = finish + "|" + reservoir["key"]
                    product["prices"][option] = reservoir["price"]
                    product["images"][option] = photo
                    product["colorLabels"][option] = COLORS[finish] + " · " + reservoir["label"]
        catalog.append(json.dumps(slug) + ": " + json.dumps(product, ensure_ascii=False))
        urls.append(f"<url><loc>{HOST}{path}</loc></url>")
        image_entries = "".join(
            f"<image:image><image:loc>{HOST}{photo}</image:loc></image:image>"
            for photo in (finish_images.values() or photos)
        )
        images.append(f"<url><loc>{HOST}{path}</loc>{image_entries}</url>")

    assets = output / "assets"
    tileable_photos = (
        ("installed", "الكبسة بعد التركيب", "الكبسة مدمجة بالحائط فوق التواليت"),
        ("details", "تفاصيل التشطيب", "تفاصيل الكبسة المخفية والإطار والأزرار"),
        ("installation", "تفاصيل التركيب", "لقطة توضيحية لقطع التركيب وقالب القص"),
    )
    tileable_buttons = []
    for index, (key, label, alt) in enumerate(tileable_photos):
        filename = f"grohe-tileable-{key}.webp"
        copyfile(source.parent / "tileable-plate" / filename, assets / filename)
        pressed = str(index == 0).lower()
        tileable_buttons.append(
            f'<button type="button" aria-pressed="{pressed}" data-tileable-photo>'
            f'<img src="/assets/{filename}" alt="" width="790" height="988" loading="lazy" decoding="async">'
            f'<span>{label}</span><span class="tileable-photo-alt" hidden>{alt}</span></button>'
        )
    tileable_gallery = (
        '<div class="tileable-gallery"><h2>الكبسة المخفية القابلة للتبليط</h2>'
        '<p>تندمج مع تشطيب الحائط، وتبقى خطوط الزرّين ظاهرة.</p>'
        '<img class="tileable-preview" src="/assets/grohe-tileable-installed.webp" '
        f'alt="{tileable_photos[0][2]}" width="790" height="988" loading="lazy" decoding="async">'
        '<div class="tileable-photo-options" role="group" aria-label="صور الكبسة المخفية">'
        + "".join(tileable_buttons) + '</div></div>'
    )
    tileable_panel = re.compile(r'(<section\b[^>]*\bid="grohe-flush-plate"[^>]*>.*?)(<div class="qty">)', re.S)
    copyfile(source / "internal-bidet.webp", assets / "internal-bidet.webp")
    copyfile(source / "wall-category.webp", assets / "wall-category.webp")
    css = (source / "categories.css").read_bytes() + (mirror_source / "gallery.css").read_bytes()
    css_name = "toilet-categories-" + sha256(css).hexdigest()[:12] + ".css"
    (assets / css_name).write_bytes(css)
    card_css = (source.parent / "catalog-card-layout.css").read_bytes()
    card_css_name = "catalog-card-layout-" + sha256(card_css).hexdigest()[:12] + ".css"
    (assets / card_css_name).write_bytes(card_css)
    choices = [
        ("stand-toilets", "تواليتات أرضية", "Stand toilets", ("stand-toilets-cover.webp",), (1536, 961)),
        ("wall-toilets", "تواليتات معلقة", "Wall toilets", ("wall-toilets-cover.webp",), (1536, 961)),
    ]

    def labels(ar, en):
        return f'<span lang="ar">{ar}</span> <bdi lang="en" dir="ltr">{en}</bdi>'

    def heading(ar, en):
        return f'<h2 data-screen-heading class="toilet-heading">{labels(ar, en)}</h2>'

    def category_tiles(tiles):
        cards = []
        for section_id, ar, en, covers, (image_width, image_height) in tiles:
            photos = "".join(
                f'<img class="toilet-choice-photo" src="/assets/{cover}" alt="" '
                f'width="{image_width}" height="{image_height}" loading="lazy" decoding="async">'
                for cover in covers
            )
            if len(covers) > 1:
                photos = '<div class="category-cover-pair">' + photos + '</div>'
            cards.append(
                f'<a class="toilet-choice" href="#{section_id}">'
                f'{photos}'
                f'<div class="toilet-choice-label">{labels(ar, en)}</div></a>'
            )
        return '<div class="toilet-choices">' + "".join(cards) + "</div>"

    for _, _, _, (cover,), _ in choices:
        copyfile(source / cover, assets / cover)
    landing = heading("تواليت", "Toilet") + category_tiles(choices)
    landing_pattern = re.compile(r'(<section\b[^>]*\bid="toilets"[^>]*>).*?</section>', re.S)
    fitting_cover = "bathroom-fittings-charcoal-cover.webp"
    accessory_cover = "bathroom-accessories-charcoal-cover.webp"
    fitting_tile_cover = "bathroom-fittings-bronze-cover.webp"
    copyfile(fitting_source / fitting_cover, assets / fitting_cover)
    copyfile(fitting_source / fitting_tile_cover, assets / fitting_tile_cover)
    copyfile(accessory_source / accessory_cover, assets / accessory_cover)
    oval_mirror_cover = "led-mirror-oval-front-cover.webp"
    copyfile(mirror_source / oval_mirror_cover, assets / oval_mirror_cover)
    accessory_landing = heading("إكسسوار حمام", "Bathroom accessory") + category_tiles([
        ("bathroom-fittings", "ملحقات الحمام", "Bathroom Fittings", (fitting_tile_cover,), (1536, 961)),
        (BATHROOM_ACCESSORIES, "إكسسوار الحمام", "Bathroom Accessories", (fitting_cover,), (1506, 1044)),
        (BATHROOM_MIRRORS, "مرايا الحمام", "Bathroom Mirrors", (oval_mirror_cover, "led-mirror-rectangular-80x60.webp"), (790, 988)),
    ])
    accessory_landing_pattern = re.compile(r'(<section\b[^>]*\bid="accessories"[^>]*>).*?</section>', re.S)
    fitting_cards = []
    grohe_fittings = (
        ("grohe-flush-plate", "كبسة لخزان دفن", "GROHE Flush Plate", "grohe-flush-plate-tileable.webp"),
        ("grohe-cistern", "خزان دفن", "GROHE Concealed Cistern", "family-cistern.webp"),
    )
    for model, ar, en, cover in grohe_fittings:
        product_page = (output / model / "index.html").read_text()
        offers = json.loads(schema_pattern.search(product_page)[2])["offers"]
        prices = [offer["price"] for offer in offers]
        price = f'من <bdi dir="ltr">${min(prices)}</bdi>'
        if model == "grohe-flush-plate":
            price += f' إلى <bdi dir="ltr">${max(prices)}</bdi>'
        fitting_cards.append(catalog_card(f"/{model}/?from=bathroom-fittings", f"/assets/{cover}",
                                          f"{ar} — {en}", bilingual_card_name(ar, en),
                                          f'<span dir="rtl">{price}</span>'))
    fittings_heading = '<h2 data-screen-heading>ملحقات الحمام</h2>'
    drain_slugs = ("hidden-floor-drain-15cm", "hidden-floor-drain-20cm", "hidden-linear-shower-drain")
    fitting_cards_by_slug = dict(zip((p["slug"] for p in fitting_products), fitting_product_cards, strict=True))
    drain_cards = [fitting_cards_by_slug.pop(slug) for slug in drain_slugs]
    fitting_cards.extend(fitting_cards_by_slug.pop(slug) for slug in DOUBLE_SHOWER_BARS)
    # Cross-list the existing families without creating separate products or prices.
    shower_cards = []
    for model in ("rain-shower-head-304", "hand-shower-set"):
        original, = re.findall(
            rf'<a class="concealed-accessory-card family-listing" href="/{model}/">(.*?)</a>',
            template, re.S,
        )
        cover, = re.findall(r'<img\b[^>]*src="([^"]+)"', original)
        ar, = re.findall(r'<strong>(.*?)</strong>', original)
        en, = re.findall(r'<bdi lang="en" dir="ltr">(.*?)</bdi>', original)
        forms, = re.findall(r'<span class="family-card-forms">(.*?)</span>', original)
        amount, = re.findall(r'<span class="concealed-accessory-price"><b>(.*?)</b>', original)
        shower_cards.append(catalog_card(
            f"/{model}/?from={BATHROOM_FITTINGS}", cover, f"{ar} — {en}",
            bilingual_card_name(ar, en) + f'<small lang="ar" dir="rtl">{forms}</small>',
            f'<span dir="rtl">{amount}</span>',
        ))
    remaining_fitting_cards = []
    for slug, card in fitting_cards_by_slug.items():
        remaining_fitting_cards.append(card)
        if slug == "bidet-sprayer-set-with-shut-off-valve":
            remaining_fitting_cards.extend(shower_cards)
    fittings_list = (
        '<div class="bathroom-fittings-layout"><div class="cabinet-gallery">' + "".join(fitting_cards)
        + '</div><div class="cabinet-gallery drain-row">' + "".join(drain_cards)
        + '</div><div class="cabinet-gallery">' + "".join(remaining_fitting_cards) + '</div></div>'
    )
    mirror_options = escape(json.dumps([
        {"id": p["slug"], "size": p["size"], "ar": p["ar"], "en": p["en"], "description": p["description"]}
        for p in mirror_products
    ], ensure_ascii=False), quote=True)
    mirrors_panel = (
        f'<section class="panel" id="{BATHROOM_MIRRORS}" data-mirror-models="{mirror_options}" hidden>'
        + heading("مرايا", "Mirror") + (mirror_source / "gallery.html").read_text()
        + '<div class="cabinet-gallery" data-mirror-grid>' + "".join(mirror_cards) + '</div></section>'
    )
    old_js = re.search(r'src="/assets/(storefront-[0-9a-f]+\.js)"', template)[1]
    script = (assets / old_js).read_text()
    anchor = '  "floor-toilet-sofa": {'
    assert script.count(anchor) == 1
    updated = script.replace(anchor, ",\n".join(catalog) + ",\n" + anchor)
    updated = updated.replace(
        'تواليت أرضي كنباية — Floor toilet sofa', SOFA_WHITE_AR + ' — ' + SOFA_WHITE_EN
    )
    updated = updated.replace('new Set(["bathroom-accessories", "bathroom-fittings"])',
                              'new Set(["bathroom-accessories", "bathroom-fittings", "bathroom-mirrors"])', 1)
    parent_link = 'back.href = parent === "java-mix" ? "/java-mix/" : "#" + parent;'
    assert updated.count(parent_link) == 1
    updated = updated.replace(parent_link, 'back.href = (["java-mix", "accessories", "toilets", "jacuzzis-bathtubs"].includes(parent) || '
                              'accessoryScreens.has(parent) || toiletScreens.has(parent)) ? "/" + parent + "/" : "#" + parent;')
    option_start = '  const orderColor = () =>'
    option_end = '  const confirmation = cartConfirmationFor(addButton);'
    assert updated.count(option_start) == updated.count(option_end) == 1
    updated = updated.replace(option_start, '  const baseOrderColor = () =>')
    updated = updated.replace(option_end, """  const bidet = screen.querySelector('[data-internal-bidet]');
  const reservoirPicker = screen.querySelector(".reservoir-picker");
  const orderColor = () => {
    if (reservoirPicker) return color + "|" + reservoirPicker.querySelector("[data-reservoir]:checked").value;
    return bidet?.checked ? color + "-BIDET" : baseOrderColor();
  };
""" + option_end)
    sync_start = '    const pendingPrice = product.prices?.[orderColor()] === null;'
    assert updated.count(sync_start) == 1
    price_setup = '  const unitPriceOutput = screen.querySelector("[data-unit-price]");'
    assert updated.count(price_setup) == 1
    updated = updated.replace(price_setup, """  const unitPriceOutput = screen.querySelector("[data-unit-price], .price-tag");
  const quantityControls = quantityOutput.closest(".qty");
  const priceParent = unitPriceOutput.parentElement;
  if (priceParent.matches(".family-summary")) {
    priceParent.querySelector("strong").textContent = "الخيار المحدد";
  }
  if (priceParent.matches(".diameter-summary")) {
    priceParent.firstElementChild.firstChild.textContent = "المقاس المحدد";
  }
  const purchaseRow = document.createElement("div");
  purchaseRow.className = "product-purchase-row";
  const priceBlock = document.createElement("div");
  priceBlock.className = "product-purchase-price";
  priceBlock.setAttribute("aria-live", "polite");
  const priceLabel = document.createElement("span");
  priceLabel.textContent = product.bundleId ? "سعر الطقم" : "سعر القطعة";
  const quantityBlock = document.createElement("div");
  quantityBlock.className = "product-purchase-quantity";
  const quantityLabel = quantityControls.querySelector(":scope > span:not([data-quantity])")
    || document.createElement("span");
  quantityLabel.textContent = "الكمية";
  quantityControls.setAttribute("role", "group");
  quantityControls.setAttribute("aria-label", "الكمية");
  const purchaseCard = document.createElement("div");
  purchaseCard.className = "product-purchase-card";
  const cartLabel = document.createElement("span");
  const cartTotal = document.createElement("bdi");
  cartTotal.dir = "ltr";
  addButton.classList.add("product-purchase-button");
  quantityControls.before(purchaseCard);
  purchaseCard.append(purchaseRow, addButton);
  if (!priceParent.hasAttribute("data-featured-unit-price")) {
    purchaseRow.append(priceBlock);
    priceBlock.append(priceLabel, unitPriceOutput);
  }
  purchaseRow.append(quantityBlock);
  quantityBlock.append(quantityLabel, quantityControls);
  unitPriceOutput.classList.add("product-unit-price");""")
    updated = updated.replace(sync_start, sync_start + """
    const priceText = pendingPrice ? "السعر قيد التحديث" : money(unitPrice(product, orderColor()));
    if (unitPriceOutput.textContent !== priceText) unitPriceOutput.textContent = priceText;
    if (screen.hasAttribute("data-double-shower-bar")) {
      unitPriceOutput.toggleAttribute("data-usd-price", priceText.startsWith("$"));
    }
    unitPriceOutput.dir = pendingPrice ? "rtl" : "ltr";
    unitPriceOutput.classList.toggle("price-pending", pendingPrice);""")
    remove_price_updates = (
        '    unitPriceOutput.textContent = money(unitPrice(product, color));\n',
        '      const price = unitPrice(product, diameter ? orderColor() : color);\n'
        '      if (unitPriceOutput) unitPriceOutput.textContent = money(price);\n',
        '      unitPriceOutput.textContent = money(unitPrice(product, orderColor()));\n',
        '  const price = screen.querySelector("[data-unit-price]");\n',
        '    price.textContent = product.prices[key] === null ? "السعر قيد التحديث" : money(product.prices[key]);\n',
    )
    for line in remove_price_updates:
        assert updated.count(line) == 1
        updated = updated.replace(line, "")
    cart_text = '    addButton.textContent = `${product.category === "concealed-sets" ? "أضف الطقم للسلة" : "أضف إلى السلة"} — ${money(quantity * unitPrice(product, orderColor()))}`;'
    assert updated.count(cart_text) == 1
    updated = updated.replace(cart_text, """    cartLabel.textContent = product.bundleId || product.category === "concealed-sets" ? "أضف الطقم للسلة" : "أضف إلى السلة";
    cartTotal.textContent = money(quantity * unitPrice(product, orderColor()));
    if (!addButton.contains(cartTotal)) addButton.replaceChildren(cartLabel, cartTotal);""")
    add_cart_start = '  addButton.addEventListener("click", () => {'
    assert updated.count(add_cart_start) == 1
    updated = updated.replace(add_cart_start, """  const tileableGallery = screen.querySelector(".tileable-gallery");
  tileableGallery?.addEventListener("click", event => {
    const button = event.target.closest("[data-tileable-photo]");
    if (!button) return;
    const preview = tileableGallery.querySelector(".tileable-preview");
    preview.src = button.querySelector("img").src;
    preview.alt = button.querySelector(".tileable-photo-alt").textContent;
    for (const option of tileableGallery.querySelectorAll("[data-tileable-photo]")) {
      option.setAttribute("aria-pressed", String(option === button));
    }
  });
  syncOrder();
""" + add_cart_start)
    updated = updated.replace('  box?.addEventListener("change", syncOrder);',
                              '  box?.addEventListener("change", syncOrder);\n  bidet?.addEventListener("change", syncOrder);\n'
                              '  reservoirPicker?.addEventListener("change", syncOrder);')
    add_item = 'function addCatalogItem(id, color, quantity) {'
    assert updated.count(add_item) == 1
    updated = updated.replace(add_item, add_item + """
  const bundleId = products[id]?.bundleId;
  if (bundleId) {
    id = bundleId;
    color = products[id].defaultColor;
    const existing = cart.find(item => itemProduct(item) === id && item.color === color);
    if (existing) {
      const previous = existing.qty;
      existing.qty = Math.max(existing.qty, quantity);
      persistCart();
      renderCart();
      return {product: products[id], color, quantity: existing.qty, alreadyPresent: previous === existing.qty};
    }
    cart.push({product: id, color, qty: quantity});
    persistCart();
    renderCart();
    return {product: products[id], color, quantity, alreadyPresent: false};
  }""", 1)
    updated = updated.replace(
        '    addCatalogItem(id, orderColor(), quantity);\n    confirmation.show(product, orderColor(), quantity);',
        '    const bundled = addCatalogItem(id, orderColor(), quantity);\n'
        '    if (bundled) confirmation.show(bundled.product, bundled.color, bundled.quantity, bundled.alreadyPresent);\n'
        '    else confirmation.show(product, orderColor(), quantity);', 1)
    updated = updated.replace('function show(product, variant, quantity) {',
                              'function show(product, variant, quantity, alreadyPresent = false) {', 1)
    updated = updated.replace('heading.textContent = "أُضيف إلى السلة";',
                              'heading.textContent = alreadyPresent ? "الطقم موجود بالسلة" : "أُضيف إلى السلة";', 1)
    updated = updated.replace('name.textContent = product.name;', 'name.textContent = product.bundleName || product.name;')
    updated = updated.replace('label.textContent = "السعر";',
                              'label.textContent = product.bundleId ? "إجمالي الأطقم" : "السعر";', 1)
    updated = updated.replace('if (quantity === 2) label', 'if (!product.bundleId && quantity === 2) label', 1)
    updated = updated.replace('if (quantity > 2) label', 'if (!product.bundleId && quantity > 2) label', 1)
    updated += "\n" + (mirror_source / "gallery.js").read_text()
    new_js = "storefront-" + sha256(updated.encode()).hexdigest()[:12] + ".js"
    (assets / new_js).write_text(updated)
    nav_file = re.search(r'src="/assets/(storefront-navigation-[a-f0-9]+\.js)"', template)[1]
    nav = (assets / nav_file).read_text()
    pair_anchor = '    const product = products[model];'
    assert nav.count(pair_anchor) == 1
    nav = nav.replace(pair_anchor, pair_anchor + '''
    const pair = product.bundleId && section.querySelector('a[data-paired-model]');
    if (pair) {
      // Carry the original listing, not the current piece, when crossing between the two pages.
      const source = query.get("pairFrom");
      const sourceProduct = (source === model || source === pair.dataset.pairedModel) && products[source];
      const originGroup = sourceProduct?.category;
      const origin = sourceProduct?.bundleId === product.bundleId &&
        (originGroup === "stand-toilets" || originGroup === "porcelain") ? source : null;
      const pairedUrl = new URL(pair.href, location.origin);
      pairedUrl.searchParams.set("pairFrom", origin || model);
      pair.href = pairedUrl.href;
      if (origin) {
        returnLink.href = "/" + originGroup + "/?model=" + encodeURIComponent(origin);
        returnLink.setAttribute("aria-label", originGroup === "stand-toilets"
          ? "الرجوع إلى التواليتات الأرضية" : "الرجوع إلى مغاسل البورسلان");
        return;
      }
    }''', 1)
    anchor_nav = '    const filtered = group === "cabinet-luxury" && bandButton;'
    assert nav.count(anchor_nav) == 1
    nav = nav.replace(anchor_nav, """    if (group === "jacuzzis-bathtubs") {
      returnLink.href = "/jacuzzis-bathtubs/?model=" + encodeURIComponent(model);
      returnLink.setAttribute("aria-label", "الرجوع إلى جاكوزي وأحواض استحمام");
      return;
    }
    if (group === "bathroom-fittings" || (from === "bathroom-fittings" &&
        Array.from(document.querySelectorAll("#bathroom-fittings a.mixer-product"))
          .some(card => card.pathname === productPath(model)))) {
      returnLink.href = "/bathroom-fittings/?model=" + encodeURIComponent(model);
      returnLink.setAttribute("aria-label", "الرجوع إلى ملحقات الحمام");
      return;
    }
    if (["wall-toilets", "stand-toilets", "bathroom-accessories", "bathroom-mirrors"].includes(group)) {
      let origin = model;
      try {
        const saved = JSON.parse(sessionStorage.getItem(positionKey));
        const slug = saved?.href.split("/")[1];
        if (saved?.section === group && products[slug]?.category === group) origin = slug;
      } catch {}
      returnLink.href = "/" + group + "/?model=" + encodeURIComponent(origin);
      returnLink.setAttribute("aria-label", "الرجوع لقائمة الموديلات");
      return;
    }
""" + anchor_nav)
    new_nav = "storefront-navigation-" + sha256(nav.encode()).hexdigest()[:12] + ".js"
    (assets / new_nav).write_text(nav)
    card = re.search(r'<a class="hero mixer-product" href="/floor-toilet-sofa/".*?</a>', template)[0]
    white_card = catalog_card(f"/{SOFA}/", "/assets/floor-toilet-sofa-white-03.webp",
                              SOFA_WHITE_AR, bilingual_card_name(SOFA_WHITE_AR, SOFA_WHITE_EN),
                              '<span dir="ltr">$250</span>')
    wall_grid = []
    for grouped, items in groupby(zip(wall_products, wall_cards), key=lambda item: card_rows.get(item[0]["slug"])):
        content = "".join(card_html for _, card_html in items)
        wall_grid.append(f'<div class="wall-color-row">{content}</div>' if grouped else content)
    for page in output.rglob("index.html"):
        html = page.read_text()
        if old_js not in html:
            continue
        if section_pattern.search(html):
            sofa_panel = detail.replace(description, escape(SOFA_2027_DESCRIPTION))
            sofa_panel = sofa_panel.replace('data-screen-heading>تواليت أرضي كنباية',
                                             'data-screen-heading lang="ar" dir="rtl">' + SOFA_WHITE_AR, 1)
            sofa_panel = sofa_panel.replace('dir="auto">Floor toilet sofa',
                                             'lang="en" dir="ltr">' + SOFA_WHITE_EN, 1)
            sofa_panel = sofa_panel.replace('<bdi>WHITE</bdi>', '<bdi>White</bdi>', 1)
            warranty = '<div class="toilet-warranty"><strong>كفالة ثبات اللون</strong><span>خمس سنوات</span></div>'
            sofa_panel = sofa_panel.replace('<div class="qty">', warranty + size_and_options("65×47") + '<div class="qty">', 1)
            html = section_pattern.sub(lambda _: sofa_panel, html, count=1)
            if page.parent.name == SOFA:
                html = html.replace(description, escape(SOFA_2027_DESCRIPTION))
                html = schema_pattern.sub(lambda m: m[1] + json.dumps(
                    dict(original_schema, name=SOFA_WHITE_AR + " — " + SOFA_WHITE_EN,
                         description=SOFA_2027_DESCRIPTION), ensure_ascii=False) + m[3], html, count=1)
        html = html.replace(old_js, new_js).replace(nav_file, new_nav).replace(card, white_card + "".join(cards))
        html = html.replace('تواليت أرضي كنباية — Floor toilet sofa', SOFA_WHITE_AR + ' — ' + SOFA_WHITE_EN)
        html = re.sub(r'(<link rel="stylesheet" href="/assets/[^"]+"[^>]*>)',
                      lambda m: m[1] + f'<link rel="stylesheet" href="/assets/{css_name}">', html, count=1)
        html = html.replace('<div class="app">',
                            f'<link rel="stylesheet" href="/assets/{card_css_name}">\n<div class="app">', 1)
        html = landing_pattern.sub(lambda m: m[1] + landing + "</section>", html)
        html = accessory_landing_pattern.sub(lambda m: m[1] + accessory_landing + "</section>", html)
        html = html.replace(fittings_heading, fittings_heading + fittings_list, 1)
        html = html.replace("</main>", mirrors_panel + "</main>", 1)
        html = tileable_panel.sub(lambda m: m[1] + tileable_gallery + m[2], html, count=1)
        for _, ar, en, _, _ in choices:
            html = html.replace(f"<h2 data-screen-heading>{ar} <bdi>{en}</bdi></h2>", heading(ar, en))
        wall_heading = heading("تواليتات معلقة", "Wall toilets")
        html = html.replace(wall_heading, wall_heading + '<div class="cabinet-gallery" data-toilet-cards>'
                            + "".join(wall_grid) + "</div>")
        html = html.replace(
            '<a class="hero mixer-product" href="/st-b809-b-porcelain-basin/">',
            "".join(porcelain_bundle_cards) + '<a class="hero mixer-product" href="/st-b809-b-porcelain-basin/">',
            1,
        )
        html = html.replace(
            '<a class="hero mixer-product" href="/st-d809-g-porcelain-basin/">',
            "".join(porcelain_cards) + '<a class="hero mixer-product" href="/st-d809-g-porcelain-basin/">',
        )
        html = html.replace(
            '<h2 data-screen-heading>إكسسوار الحمام</h2>',
            '<h2 data-screen-heading>إكسسوار الحمام</h2>'
            + '<div class="cabinet-gallery">' + "".join(accessory_cards) + '</div>',
        )
        for attr, entries in (("data-saved", favorites), ("data-search-product", searches)):
            marker = f'<a href="/{SOFA}/" {attr}='
            html = html.replace(marker, "".join(entries) + marker)
        key = '&quot;floor-toilet-sofa&quot;:'
        page.write_text(html.replace(key, ",".join(shares) + "," + key))
    for filename, entries in (("sitemap.xml", urls), ("product-images.xml", images)):
        file = output / filename
        file.write_text(file.read_text().replace("</urlset>", "".join(entries) + "</urlset>"))
