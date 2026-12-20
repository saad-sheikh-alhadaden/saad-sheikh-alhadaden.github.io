"""Install gallery-based basin mixers and selected Antique showers."""
from html import escape, unescape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from goccia_products import (
    AR, BASE, CATALOG, COLLECTION, COLLECTION_URL, HEAD_ANCHOR, TEAM,
    breadcrumb, dump, get_panel, personalize_head, replace_once, schema_tag,
)
from home_showcase import asset

MEDIA = Path(__file__).with_name("basin-batch")
PAINT = {
    "Warm Ivory":"#ddc9a8",
    "Pearl White":"#e7e7e5",
    "White Marble":"linear-gradient(125deg,#edece7 42%,#9a9b9a 47%,#f3f1ec 54%)",
    "Black Marble":"linear-gradient(125deg,#1d1b19 42%,#d0cdca 47%,#191919 51%)",
    "Burgundy Ombre":"linear-gradient(155deg,#390a12,#721d29,#80716d)",
    "Black Speckle":"radial-gradient(circle,#aaa8a1 1px,#242323 2px)",
    "BRUSHED GOLD":"linear-gradient(135deg,#9b7f4b,#ead9a2,#b59a60)",
    "WHITE":"#f7f6f2",
    "CHROME":"linear-gradient(135deg,#70787d,#f2f4f4,#9ba2a8)",
    "GRAY":"#686b6d",
    "GOLD":"linear-gradient(135deg,#987137,#ffe19a,#b5894a)",
    "ROSE GOLD":"linear-gradient(135deg,#9c5e55,#fac8b3,#b07067)",
    "BRUSHED ANTIQUE BRONZE":"linear-gradient(135deg,#402c20,#a37144,#694628)",
    "BRONZE":"linear-gradient(135deg,#57391d,#bf904e,#805523)",
    "BLACK":"#222",
    "BLACK AND ROSE GOLD":"linear-gradient(110deg,#222 48%,#bf8272 51%)",
    "BLACK AND CHROME":"linear-gradient(110deg,#222 48%,#c7cbd0 51%)",
    "WHITE AND CHROME":"linear-gradient(110deg,#f7f6f2 48%,#adb5bc 51%)",
}
FINISH_BOX = """
.basin-batch-colors {border:1px solid #b5a58b;border-radius:12px;padding:10px 12px;margin:12px 0;}
.basin-batch-colors > .goccia-finish-heading {margin:0 0 7px;font-weight:700;}
.basin-batch-colors > .goccia-swatches {margin:0;}
"""

def install_basin_batch(out):
    rows = json.loads((MEDIA / "products.json").read_text())
    source_path = out / "goccia" / "index.html"
    template = source_path.read_text()
    template_panel = get_panel(template, "goccia")
    old_catalog, = CATALOG.findall(template)
    catalog = (out / old_catalog.lstrip("/")).read_text()
    logo, = re.findall(r'<div class="milano-price-row">.*?</div>',
                      get_panel((out / "cobra/index.html").read_text(),"cobra-classic"), re.S)
    finish_css = asset(out,"basin-mixer-finish-box.css",FINISH_BOX.encode())
    share_entries = {}
    records = {}
    by_group = {"tall": [], "short": []}
    paths = []
    antique_products = []
    luxury_cards = []
    for order,row in enumerate(rows):
        slug, ar, en = (row[k] for k in ("slug","ar","en"))
        description, prices = row["description"], row["prices"]
        group, origin = row["group"], row.get("origin")
        brand = row.get("brand", "Milano" if origin == "Italy" else None)
        route = f"/{slug}/"
        antique = group == "antique"
        luxury = group == "luxury"
        parent = "/antique-collection/" if antique else "/mixers/" if luxury else f"{COLLECTION_URL}{group}/"
        if group not in {*by_group, "antique", "luxury"} or (out / slug).exists():
            raise ValueError(f"Bad or duplicate basin mixer route: {route}")
        paths.append(route)
        photos = {color:[asset(out,f,(MEDIA/f).read_bytes()) for f in filenames]
                  for color,filenames in row["photos"].items()}
        if set(photos)!=set(prices) or any(not v for v in photos.values()) or origin not in (None,"Italy","Germany"):
            raise ValueError(f"Missing photo, price, or valid origin: {slug}")
        default = next(iter(prices))
        cover = photos[default][0]
        price = prices[default]
        list_order = 0.3 + order/100
        if luxury:
            # Put the shared search record beside the corresponding listing card.
            anchor = re.escape(row["after"])
            pattern = rf'^  "{anchor}": \{{.*?^  \}},'
            prior, = re.findall(pattern, catalog, re.M | re.S)
            list_order = float(re.search(r'"listOrder":\s*(\d+(?:\.\d+)?)', prior)[1]) + .25
        search_terms = row.get("search_terms", "")
        records[slug] = {
            "listOrder": list_order, "listPath": route, "listLabel": f"{ar} · {en}",
            "name": f"{ar} · {en}", "search": f"{AR} {ar} {en} {' '.join(prices)} {search_terms}".strip(),
            "category": "antique-collection" if antique else "mixers" if luxury else COLLECTION, "price": price, "prices":prices, "defaultColor": default,
            "images":{color:images[0] for color,images in photos.items()},
            "favoriteKey":f"saad-{slug}-favorite",
        }
        share_entries[slug] = {"path":route,"title":f"{ar} | {TEAM}","label":"مشاركة المنتج"}
        if antique:
            antique_products.append(slug)
        elif luxury:
            luxury_cards.append((f'/{row["after"]}/', route, ar, en, cover, min(prices.values()) if row.get("card_from") else price, row.get("card_from", False), row.get("card_finish_label", "كروم")))
        else:
            by_group[group].append((route,ar,en,cover,price, origin if row.get("card_origin") else None))

        panel = replace_once(template_panel,
            'id="goccia" data-basin-height-parent="/basin-mixers/short/"',
            f'id="{slug}"' if antique else f'id="{slug}" data-basin-height-parent="{parent}"')
        panel = replace_once(panel, "خلاط مغسلة غوتشيا</h1>",f"{escape(ar)}</h1>")
        panel = panel.replace("Goccia Basin Mixer",escape(en))
        panel,n = re.subn(r'<img\b[^>]*fetchpriority="high">',
            f'<img width="790" height="988" src="{cover}" alt="{escape(ar)} · {default}" decoding="async" fetchpriority="high">',
            panel,count=1)
        if n!=1:
            raise ValueError(f"Expected one Goccia cover template: {slug}")

        buttons = []
        thumb_buttons = []
        for color, images in photos.items():
            state = str(color==default).lower()
            buttons.append(f'<button type="button" class="goccia-swatch" data-color="{color}" '
                f'style="--store-finish:{PAINT[color]}" aria-pressed="{state}">'
                '<span class="goccia-dot" aria-hidden="true"></span>'
                f'<bdi lang="en" dir="ltr">{color}</bdi></button>')
            for i,path in enumerate(images,1):
                thumb_buttons.append(f'<button type="button" data-gallery-color="{color}" data-gallery-src="{path}" '
                    f'data-width="790" data-height="988" aria-label="{escape(ar)} · {color} · {i}" '
                    f'aria-pressed="{str(color==default and i==1).lower()}"{" hidden" if color!=default else ""}>'
                    f'<img width="790" height="988" src="{path}" alt="" loading="lazy" decoding="async"></button>')
        panel = re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)',
                       lambda m:m[1]+"".join(thumb_buttons)+m[2],panel,count=1,flags=re.S)
        colors = (f'<div class="basin-batch-colors"><p class="goccia-finish-heading" id="goccia-finishes">'
                  f'الألوان المتاحة ({len(prices)})</p>'
                  f'<div class="goccia-swatches" role="group" aria-labelledby="goccia-finishes">{"".join(buttons)}</div></div>')
        panel = re.sub(r'<p class="goccia-finish-heading"[^>]*>.*?</p>\s*<div class="goccia-swatches"[^>]*>.*?</div>',
                       lambda _:colors,panel,count=1,flags=re.S)
        panel = panel.replace("$60",f"${price}")
        label = ("آنتيك" if antique else "الخلاطات الفاخرة" if luxury
                 else "خلاطات مغسلة مرتفعة" if group=="tall" else "خلاطات مغسلة قصيرة")
        if antique:
            panel = re.sub(r'<div class="warranty">.*?</div>', "", panel, count=1, flags=re.S)
        panel = replace_once(panel,'<p class="category"><a href="/basin-mixers/">خلاطات مغسلة</a></p>',
                             f'<p class="category"><a href="{parent}">{label}</a></p>')
        panel = re.sub(r'<p class="product-description">.*?</p>',
                       lambda _:f'<p class="product-description">{escape(description)}</p>',panel,count=1,flags=re.S)
        if origin:
            panel = panel.replace('<p class="price-tag">',f'<span class="velato-origin" lang="en" dir="ltr">Made in {origin}</span>\n        <p class="price-tag">',1)
        if brand == "Milano":
            panel = panel.replace('<div class="qty">',logo+'<div class="qty">',1)
        schema = {
            "@type":"Product","url":BASE+route,"name":ar,"alternateName":en,
            "description":description,"sku":row.get("sku",slug.removeprefix("basin-")),"color":list(prices),
            "image":[BASE+path for images in photos.values() for path in images],
            "offers":{"@type":"Offer","url":BASE+route,"price":price,"priceCurrency":"USD"},
        }
        if origin:
            schema["countryOfOrigin"]={"@type":"Country","name":origin}
        if brand:
            schema["brand"]={"@type":"Brand","name":brand}
        # The Ottoman basin has one selling price; its finishes are not separate merchant offers.
        if len(prices)>1 and not (slug == "ottoman-hammam-basin" and len(set(prices.values())) == 1):
            schema["offers"]={"@type":"AggregateOffer","priceCurrency":"USD","lowPrice":min(prices.values()),
                              "highPrice":max(prices.values()),"offerCount":len(prices)}
        document = personalize_head(replace_once(template,template_panel,panel),route,f"{ar} | {TEAM}",
            description,schema_tag(schema).replace('<script type=', '<script id="store-product-schema" type=', 1)+
            breadcrumb(*(((label,parent),(ar,route)) if antique or luxury else
                         ((AR,COLLECTION_URL),(label,parent),(ar,route)))),cover)
        if antique:
            document = re.sub(r'<script defer src="/assets/basin-section-return-[^"]+"></script>\s*', "", document)
        document = document.replace(HEAD_ANCHOR,HEAD_ANCHOR+f'\n<link rel="stylesheet" href="{finish_css}">',1)
        (out/slug).mkdir()
        (out/slug/"index.html").write_text(document)

    for group, cards in by_group.items():
        dest = out / COLLECTION / group / "index.html"
        s = dest.read_text()
        panel = get_panel(s,COLLECTION)
        cards_html = "".join(
            f'<a class="hero mixer-product" href="{route}"><img width="790" height="988" src="{cover}" '
            f'alt="{escape(ar)}" decoding="async" loading="lazy"><div class="mixer-product-copy">'
            f'<strong>{escape(ar)}</strong><small><bdi lang="en" dir="ltr">{escape(en)}</bdi></small> '
            + (f'<small lang="en" dir="ltr">Made in {origin}</small>' if origin else "")
            + f'<span class="basin-card-price" dir="ltr">${price}</span></div></a>'
            for route,ar,en,cover,price,origin in cards)
        panel_new,n = re.subn(r'(</div>\s*</section>)$',lambda m:cards_html+m[1],panel,count=1)
        if n!=1:
            raise ValueError("Missing basin mixer gallery")
        s=replace_once(s,panel,panel_new)
        def collection_schema(m):
            node=json.loads(m[1])
            if node.get("@type")!="CollectionPage":
                return m[0]
            entry=node["mainEntity"]
            offset=len(entry["itemListElement"])
            entry["itemListElement"].extend({"@type":"ListItem","position":i,"url":BASE+card[0]}
                                            for i,card in enumerate(cards,offset+1))
            entry["numberOfItems"]=len(entry["itemListElement"])
            return '<script type="application/ld+json">'+dump(node)+'</script>'
        s=re.sub(r'<script type="application/ld\+json">(.*?)</script>',collection_schema,s)
        dest.write_text(s)

    def add_luxury_cards(document, required=False):
        for anchor, route, ar, en, cover, price, price_from, cover_finish in luxury_cards:
            price_markup = f'<span dir="rtl">من <bdi dir="ltr">${price}</bdi></span>' if price_from else f'<span dir="ltr">${price}</span>'
            card = (f'<a class="hero mixer-product" href="{route}"><img width="790" height="988" '
                    f'src="{cover}" alt="{escape(ar)} · {escape(cover_finish)}" decoding="async" loading="lazy">'
                    f'<div class="mixer-product-copy"><strong>{escape(ar)}</strong>'
                    f'<small><bdi lang="en" dir="ltr">{escape(en)}</bdi></small> '
                    f'{price_markup}</div></a>')
            pattern = r'<a class="[^"]*\bmixer-product\b[^"]*" href="' + re.escape(anchor) + r'">.*?</a>'
            document, count = re.subn(pattern, lambda m: m[0] + "\n      " + card, document, flags=re.S)
            if count > 1 or (required and count != 1):
                raise ValueError(f"Unexpected luxury mixer anchor {anchor}: {count}")
            def listing_schema(m):
                node = json.loads(m[1])
                if node.get("@type") != "CollectionPage" or node.get("url") != BASE + "/mixers/":
                    return m[0]
                listing = node["mainEntity"]
                entries = listing["itemListElement"]
                index, = [i for i, item in enumerate(entries) if item["url"] == BASE + anchor]
                entries.insert(index + 1, {"@type": "ListItem", "url": BASE + route, "name": f"{ar} {en}"})
                for position, item in enumerate(entries, 1):
                    item["position"] = position
                listing["numberOfItems"] = len(entries)
                return '<script type="application/ld+json">' + dump(node) + '</script>'
            if count:
                document = re.sub(r'<script type="application/ld\+json">(.*?)</script>',
                                  listing_schema, document, flags=re.S)
        return document

    catalog = replace_once(catalog,"const products = {","const products = {"+
        "".join(f'\n  "{slug}": {dump(record)},' for slug,record in records.items()))
    if antique_products:
        catalog = replace_once(catalog, '  back.hidden = active === "home";',
            '  back.hidden = active === "home";\n'
            f'  if ({dump(antique_products)}.includes(active)) back.href = "/antique-collection/";')
    new_catalog = asset(out,"storefront-catalog.js",catalog.encode())
    encoded_share=escape(dump(share_entries)[1:-1],quote=True)
    for page in out.rglob("index.html"):
        document=page.read_text()
        if CATALOG.search(document) and old_catalog in document:
            document = add_luxury_cards(document, required=page == out / "mixers" / "index.html")
            page.write_text(document.replace(old_catalog,new_catalog)
                            .replace('data-share-pages="{','data-share-pages="{'+encoded_share+',',1))
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap=out/"sitemap.xml"
    tree=ET.parse(sitemap)
    for route in paths:
        ET.SubElement(ET.SubElement(tree.getroot(),f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+route
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
