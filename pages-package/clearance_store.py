"""Publish the clearance collection with the owner’s final-price convention."""
from decimal import Decimal
from html import escape
from pathlib import Path
import json
import re
from xml.etree import ElementTree as ET

from basin_batch import PAINT
from goccia_products import (
    BASE, CATALOG, TEAM, dump, get_panel, personalize_head, replace_once, schema_tag,
)
from home_clearance import CARD, CSS as TEASER_CSS
from home_showcase import asset
from milano import LOGO

MEDIA = Path(__file__).with_name("clearance-stock")
ROUTE = "/clearance/"
TITLE_AR = "تصفية مختارات SAAD"
TITLE_EN = "SAAD Clearance"
NOTE = "أسعار التصفية نهائية ولا تُجمع مع عروض أخرى."
STOCK_NOTE = "كمية محدودة."
LISTING_KINDS = {
    "basin": "خلاطات مغاسل",
    "bath": "خلاطات بانيو",
    "toilet": "خلاطات تواليت",
    "kitchen": "خلاطات مطبخ",
    "shower": "شاورات",
    "vessel": "جرون مغاسل",
    "accessories": "إكسسوارات",
    "other": "قطع أخرى",
}


def listing_kinds(row):
    # Filter by intended uses without duplicating cards or changing cart categories.
    kinds = row.get("listingKinds")
    if kinds is None:
        kind = row.get("listingKind")
        if kind is None and "basin mixer" in row["en"].lower():
            kind = "basin"
        kinds = [kind]
    if not isinstance(kinds, list) or not kinds or any(k not in LISTING_KINDS for k in kinds):
        raise ValueError(f"Unknown clearance listing kinds for {row['slug']}: {kinds}")
    return kinds

CSS = """
#home a.saad-clearance-teaser {
 display:flex; align-items:center; gap:clamp(8px,2.7vw,17px);
 min-height:114px; padding:13px clamp(10px,3.8vw,22px);
 border:1px solid #ac8459; border-radius:17px;
 text-decoration:none; box-sizing:border-box;
 background: radial-gradient(ellipse at 98% 20%,#74513083,transparent 58%),
   linear-gradient(110deg,#3b2a1c,#261e17 64%,#322417);
 box-shadow:inset 0 1px 0 #f0c89529,0 5px 16px #0e0a0670;
}
#home a.saad-clearance-teaser .saad-clearance-teaser__icon {
 box-sizing:border-box; flex:0 0 clamp(44px,13vw,60px);
 width:clamp(44px,13vw,60px); height:clamp(44px,13vw,60px);
 border:1px solid #f3cd9480; border-radius:14px; color:#2c190f;
 background:linear-gradient(145deg,#f7d6a5,#c48f58);
 box-shadow:0 3px 12px #160e0980,inset 0 1px 0 #ffe9c9b0;
}
#home a.saad-clearance-teaser .saad-clearance-teaser__icon svg {
 width:clamp(26px,8vw,33px); height:clamp(26px,8vw,33px);
 stroke-width:1.55; filter:none;
}
#home a.saad-clearance-teaser .saad-clearance-teaser__copy { gap:3px; }
#home a.saad-clearance-teaser .saad-clearance-teaser__copy strong {
 display:flex; flex-wrap:wrap; align-items:baseline; gap:1px 7px;
 line-height:1.12; color:#fff0d9;
}
#home a.saad-clearance-teaser .saad-clearance-teaser__lead {
 font-size:clamp(22px,6.1vw,30px); font-weight:800;
}
#home a.saad-clearance-teaser .saad-clearance-teaser__name {
 font-size:clamp(15px,4.35vw,22px); font-weight:750; white-space:nowrap;
}
#home a.saad-clearance-teaser .saad-clearance-teaser__copy small {
 color:#eed0a6; font-size:clamp(.72rem,3.15vw,.91rem); margin-block-start:3px;
}
#home a.saad-clearance-teaser .saad-clearance-teaser__photo {
 display:block; flex:none; width:clamp(44px,17%,82px); height:auto;
 aspect-ratio:702/817; object-fit:contain; border-radius:9px;
}
#home a.saad-clearance-teaser:focus-visible {outline:2px solid #efcfa5; outline-offset:3px;}
#home a.saad-clearance-teaser .saad-clearance-teaser__chevron {
 width:18px;height:18px;color:#edc498;transform:rotate(90deg);
}
@media (max-width:360px) {
 #home a.saad-clearance-teaser .saad-clearance-teaser__chevron {width:13px;height:13px;}
 #home a.saad-clearance-teaser {gap:7px;}
}
#clearance .clearance-note {max-width:38ch; margin:.35rem auto 0;color:#e3c9a6;font-size:.92rem;line-height:1.55;text-align:center;}
#clearance .cabinet-gallery {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));align-items:stretch;}
@media (max-width:560px) {
 #clearance .cabinet-gallery {gap:clamp(5px,1.8vw,9px);}
 #clearance .cabinet-gallery .clearance-copy {padding:.45rem .37rem .55rem;gap:3px;}
 #clearance .clearance-copy strong {font-size:clamp(.72rem,3.05vw,.88rem);line-height:1.35;}
 #clearance .clearance-copy small {font-size:clamp(.65rem,2.7vw,.76rem);line-height:1.35;}
 #clearance .clearance-price {font-size:clamp(.95rem,4vw,1.15rem);}
}
#clearance .cabinet-gallery > a.hero,
#clearance .clearance-brass-row > a.hero {display:flex;flex-direction:column;min-width:0;}
#clearance .clearance-copy {display:flex;flex:1;flex-direction:column;gap:4px;padding:.65rem .65rem .75rem;}
#clearance .clearance-copy strong, #clearance .clearance-copy small {overflow-wrap:anywhere;}
#clearance .clearance-price {align-self:flex-end;margin-top:auto;padding-top:.28rem;}
#clearance .clearance-copy small {color:#bfb09e;}
#clearance .clearance-card-brand {
 display:flex;flex-wrap:wrap;align-items:center;gap:4px 7px;
 color:#e3c9a6;font-size:clamp(.61rem,2.4vw,.77rem);
}
#clearance .clearance-card-brand img {
 width:48px;max-width:100%;height:auto;object-fit:contain;
}

#clearance .clearance-price {color:#ffe0aa;font-size:clamp(1.05rem,5vw,1.35rem);font-weight:750;}
#clearance .clearance-policy {
 margin:.4rem auto .7rem;padding-inline:16px;max-width:48ch;
 color:#d5c2a8;font-size:clamp(.76rem,2.95vw,.9rem);line-height:1.55;text-align:center;
}
section[data-clearance-product] .clearance-formatted-price {
 direction:ltr; unicode-bidi:isolate; white-space:nowrap; font-variant-numeric:tabular-nums;
}
section[data-clearance-product] .product-purchase-row .clearance-formatted-price {
 color:#735632; font-weight:750;
}
section[data-clearance-product] .clearance-formatted-price .clearance-price-currency,
section[data-clearance-product] .clearance-formatted-price .clearance-price-cents {
 font-size:.64em; font-weight:650;
}

section[data-clearance-product] .clearance-color {
 display:flex;flex-wrap:wrap;align-items:center;gap:.55rem .7rem;margin:.75rem 0 1rem;
}
section[data-clearance-product] .clearance-finish {
 display:inline-flex;align-items:center;justify-content:flex-start;gap:.62rem;
 border:0;background:none;color:#30271b;margin:0;padding:0;
 min-height:24px;min-width:0;font:inherit;line-height:1.25;text-align:start;
}
section[data-clearance-product] .clearance-finish > bdi {
 font-size:.78rem;font-weight:750;line-height:1.25;
}
section[data-clearance-product] .clearance-finish-dot {
 flex:0 0 .95rem;width:.95rem;height:.95rem;box-sizing:border-box;
 border:1px solid #756858;border-radius:50%;background:var(--store-finish);
 box-shadow:0 0 0 2px #f4eddd,0 0 0 3px #8f7759;
}
section[data-clearance-product] [data-clearance-finishes] .clearance-finish {
 min-height:44px;padding:0 .8rem;border:1px solid #ac977a;border-radius:8px;
}
section[data-clearance-product] [data-clearance-finishes] .clearance-finish[aria-pressed="true"] {
 border-color:#6e5334;background:#e8d9c0;box-shadow:inset 0 0 0 1px #6e5334;
}
section[data-clearance-product] .basin-warranty {
 padding:.8rem 0 0;margin:.9rem 0 0;border:0;border-top:1px solid #c0aa8c;background:none;border-radius:0;
}
"""


def trail(*items):
    return schema_tag({"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i,"name":label,"item":BASE+path}
        for i,(label,path) in enumerate((("الرئيسية","/"),(TITLE_AR,ROUTE),*items),1)
    ]})


def clearance_price(raw, *, exact=False):
    # Whole-dollar inputs are source amounts unless the owner explicitly sets a final amount.
    # An explicitly fractional price is preserved and cannot be adjusted twice.
    if type(raw) not in (int, Decimal):
        raise ValueError("Clearance requires a positive price in USD")
    amount = Decimal(raw)
    cent = Decimal("0.01")
    if not amount.is_finite() or amount <= 0 or amount != amount.quantize(cent):
        raise ValueError("Clearance requires a positive price with at most two decimal places")
    return amount - cent if not exact and amount == amount.to_integral_value() else amount


BRASS_CLEARANCE_ROWS = {
    "chrome": ("clearance-brass-bath-chrome", "clearance-brass-wall-chrome", "clearance-brass-deck-chrome"),
    "chrome-gold": ("clearance-brass-bath-chrome-gold", "clearance-brass-wall-chrome-gold", "clearance-brass-deck-chrome-gold"),
}


VESSEL_CLEARANCE_ROWS = {
    "white": tuple(f"clearance-vessel-basin-{n}" for n in (301, 302, 303)),
    "glass": tuple(f"clearance-vessel-basin-{n}" for n in (304, 305, 306)),
}


def clearance_listing_cards(cards):
    """Keep approved three-product groups together even when new items are added."""
    by_slug = {slug: card for slug, _, card in cards}
    row_groups = (("brass", BRASS_CLEARANCE_ROWS), ("vessel", VESSEL_CLEARANCE_ROWS))
    starts, grouped = {}, set()
    for name, rows in row_groups:
        members = tuple(slug for slugs in rows.values() for slug in slugs)
        if not all(slug in by_slug for slug in members):
            raise ValueError(f"Incomplete fixed {name} clearance rows")
        starts[members[0]] = (name, rows)
        grouped.update(members)
    rendered, placed = [], []
    for slug, _, card in cards:
        if slug not in grouped:
            rendered.append(card)
            placed.append(slug)
        elif slug in starts:
            name, rows = starts[slug]
            for label, slugs in rows.items():
                rendered.append(f'<div class="clearance-{name}-row" data-clearance-{name}-row="{label}">'
                                + "".join(by_slug[item] for item in slugs) + '</div>')
                placed.extend(slugs)
    return "".join(rendered), [f"/{slug}/" for slug in placed]


def install_clearance(out):
    rows=json.loads((MEDIA/"products.json").read_text(), parse_float=Decimal)
    if not rows:
        raise ValueError("Clearance requires at least one listing")
    template=(out/"basin-mixers/index.html").read_text()
    old_catalog,=CATALOG.findall(template)
    catalog=(out/old_catalog.lstrip("/")).read_text()
    css=asset(out,"saad-clearance.css",(TEASER_CSS+CSS).encode())
    cards, records, share, routes = [], {}, { "clearance": {"path":ROUTE,"title":f"{TITLE_AR} | {TEAM}",
                                                           "label":"مشاركة قسم التصفية"} }, []

    def enhance(document):
        return replace_once(document,'<meta charset="utf-8">',
                            f'<meta charset="utf-8">\n<link rel="stylesheet" href="{css}">')

    for order,row in enumerate(rows):
        slug,ar,en,color,base_price,origin,description=(row[k] for k in ("slug","ar","en","color","price","origin","description"))
        pattern = row.get("pattern")
        size = row.get("sizeCm")
        size_label = f'<bdi lang="en" dir="ltr">{size} CM</bdi>' if size else ""
        card_spec = (f'<small>{escape(pattern + " · ") if pattern else ""}{size_label}</small>' if size else "")
        amount = clearance_price(base_price, exact=row.get("exactPrice") is True)
        price = float(amount)  # JSON numeric value for the cart, structured data and quote.
        price_label = f"{amount:.2f}"
        dollars, cents = price_label.split(".")
        route=f"/{slug}/"
        if not slug.startswith("clearance-") or route in routes or (out/slug).exists():
            raise ValueError(f"Bad or duplicate clearance route {route}")
        routes.append(route)
        source=row["photo"]
        cover=asset(out,source,(MEDIA/source).read_bytes())
        images={color:cover}
        for finish, photo in row.get("variantPhotos", {}).items():
            if finish in images or pattern:
                raise ValueError(f"Invalid clearance variant {finish}: {slug}")
            images[finish]=asset(out,photo,(MEDIA/photo).read_bytes())
        gallery_photos = [cover]
        for photo in row.get("galleryPhotos", []):
            if len(images) != 1 or photo == source:
                raise ValueError(f"Invalid extra clearance photo: {slug}")
            gallery_photos.append(asset(out,photo,(MEDIA/photo).read_bytes()))
        def finish_paint(finish):
            return PAINT.get(finish) or {"WHITE":"#fff","BLACK BRONZE":"linear-gradient(130deg,#232326 70%,#b77d60 74%,#30282a 84%)", "BLUE":"linear-gradient(135deg,#10264f,#3985ce,#183968)", "ROSE GOLD":"linear-gradient(135deg,#a65e49,#f9c0a3,#ba7660)", "GOLD":"linear-gradient(135deg,#9a651e,#ffe2a0,#b78736)", "CHROME AND GOLD":"linear-gradient(112deg,#9aa0a4 10%,#f4f4f3 44%,#a17028 48%,#ffdb85 73%,#9e6d24)", "ANTIQUE BLACK":"linear-gradient(130deg,#232222 73%,#95694e 75%,#232222 84%)", "SATIN":"linear-gradient(125deg,#716960,#d7ccbc,#a49786)", "BRUSHED ROSE GOLD":"linear-gradient(125deg,#884e42,#e7a58d,#b56c5b)"}[finish]
        share[slug]={"path":route,"title":f"{ar} | {TEAM}","label":"مشاركة المنتج"}
        records[slug]={
            "name":f"{ar} · {en}","listLabel":f"{ar} · {en}","listPath":route,
            "listOrder":70+order/10,"search":f"{TITLE_AR} {ar} {en} {color}",
            "category":"clearance","price":price,"finalClearancePrice":True,
            "defaultColor":color,"images":images,"favoriteKey":f"saad-{slug}-favorite",
        }
        kinds = listing_kinds(row)
        kind_tags = " ".join(kinds)
        shell_slug="basin-ff-2020-5" if origin=="Italy" else "basin-ch-030"
        shell=(out/shell_slug/"index.html").read_text()
        panel=get_panel(shell,shell_slug)
        card_brand = ""
        if row.get("cardBrand") and origin=="Italy":
            logo, = LOGO.findall(panel)
            logo_src, = re.findall(r' src="([^"]+)"', logo)
            card_brand = (f'<span class="clearance-card-brand" lang="en" dir="ltr">'
                          f'<img src="{logo_src}" alt="Milano Italy" loading="lazy" decoding="async">Made in Italy</span>')
        cards.append((slug, kinds, f'<a class="hero mixer-product" href="{route}" data-clearance-kind="{kind_tags}"><img width="790" height="988" '
                     f'src="{cover}" alt="{escape(ar)}" loading="lazy" decoding="async">'
                     f'<div class="clearance-copy"><strong>{escape(ar)}</strong>'
                     '<div class="clearance-price-block"><span class="clearance-price-caption">سعر التصفية</span>'
                     f'<bdi class="clearance-price" dir="ltr"><span class="clearance-price-currency">$</span>'
                     f'<span class="clearance-price-dollars">{dollars}</span>'
                     f'<span class="clearance-price-cents">.{cents}</span></bdi></div>'
                     f'<small><bdi lang="en" dir="ltr">{escape(en)}</bdi></small>{card_spec}{card_brand}</div></a>'))

        updated=replace_once(panel,f'id="{shell_slug}" data-basin-height-parent="/basin-mixers/short/"',
                             f'id="{slug}" data-clearance-product')
        updated,n=re.subn(r'<img\b[^>]*fetchpriority="high">',lambda _:
                          f'<img width="790" height="988" src="{cover}" alt="{escape(ar)} · {color}" decoding="async" fetchpriority="high">',
                          updated,count=1)
        if n!=1:
            raise ValueError(f"Missing clearance cover placeholder: {slug}")
        gallery="".join(
            f'<button type="button" data-gallery-color="{color}" data-gallery-src="{path}" data-width="790" data-height="988" '
            f'aria-label="{escape(ar)} · {color}" aria-pressed="{str(i == 0).lower()}"><img width="790" height="988" src="{path}" '
            'alt="" loading="lazy" decoding="async"></button>'
            for i,path in enumerate(gallery_photos)
        ) if len(images)==1 else ""
        updated=re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)',lambda m:m[1]+gallery+m[2],
                       updated,count=1,flags=re.S)
        updated=re.sub(r'<p class="category">.*?</p>',f'<p class="category"><a href="{ROUTE}">{TITLE_AR}</a></p>',updated,count=1,flags=re.S)
        updated=re.sub(r'(<h1 data-screen-heading>).*?</h1>',lambda m:m[1]+escape(ar)+'</h1>',updated,count=1,flags=re.S)
        updated=re.sub(r'(<p class="product-model-name"[^>]*><bdi[^>]*>).*?</bdi>',lambda m:m[1]+escape(en)+'</bdi>',updated,count=1,flags=re.S)
        updated=re.sub(r'(aria-label="إضافة )[^"]+(")',lambda m:m[1]+escape(en)+" إلى المفضّلة"+m[2],updated,count=1)
        updated=re.sub(r'<p class="price-tag">.*?</p>',lambda _:
                       '<p class="price-tag clearance-formatted-price" dir="ltr">'
                       '<span class="clearance-price-currency">$</span>'
                       f'<span class="clearance-price-dollars">{dollars}</span>'
                       f'<span class="clearance-price-cents">.{cents}</span></p>',updated,count=1)
        updated=re.sub(r'(<button class="action" data-add-cart[^>]*>).*?</button>',lambda m:
                       f'{m[1]}أضف إلى السلة — ${price_label}</button>',updated,count=1,flags=re.S)
        updated=re.sub(r'<p class="product-description">.*?</p>',lambda _:
                       f'<p class="product-description">{escape(description)}</p>',updated,count=1,flags=re.S)
        if pattern:
            swatch=(f'<div class="clearance-color"><span>النقشة:</span>'
                    f'<span>{escape(pattern)}</span></div>')
        else:
            multiple=' data-clearance-finishes' if len(images)>1 else ''
            buttons="".join(
                f'<button type="button" class="clearance-finish" data-color="{escape(finish)}" '
                f'style="--store-finish:{finish_paint(finish)}" aria-pressed="{str(finish==color).lower()}">'
                f'<span class="clearance-finish-dot" aria-hidden="true"></span>'
                f'<bdi lang="en" dir="ltr">{escape(finish)}</bdi></button>'
                for finish in images
            )
            swatch=f'<div class="clearance-color"{multiple}><span>اللون:</span>{buttons}</div>'
        if size:
            swatch+=f'<p class="clearance-size">القطر: {size_label}</p>'
        updated,n=re.subn(r'<div class="basin-batch-colors[^"]*">.*?</div></div>',lambda _:swatch,updated,count=1,flags=re.S)
        if n!=1:
            raise ValueError(f"Missing clearance color placeholder: {slug}")
        product_schema={"@type":"Product","url":BASE+route,"name":ar,"alternateName":en,
                        "description":description,"sku":row["model"],"image":[BASE+path for path in gallery_photos],"color":color,
                        "offers":{"@type":"Offer","url":BASE+route,"price":price,"priceCurrency":"USD"}}
        if len(images)>1:
            product_schema={
                "@type":"ProductGroup","url":BASE+route,"name":ar,"alternateName":en,
                "description":description,"productGroupID":row["model"],"image":[BASE+cover],
                "variesBy":["https://schema.org/color"],
                "hasVariant":[
                    {"@type":"Product","name":f"{ar} · {finish}","color":finish,
                     "sku":f"{row['model']}-{finish}","image":[BASE+image],
                     "offers":{"@type":"Offer","url":f"{BASE}{route}?color={finish}","price":price,"priceCurrency":"USD"}}
                    for finish,image in images.items()
                ],
            }
        if pattern:
            product_schema.pop("color")
            product_schema["pattern"]=pattern
        if origin=="Italy":
            product_schema.update(countryOfOrigin={"@type":"Country","name":"Italy"},
                                  brand={"@type":"Brand","name":"Milano"})
        doc=personalize_head(replace_once(shell,panel,updated),route,f"{ar} | {TEAM}",description,
                             schema_tag(product_schema).replace('<script type=', '<script id="store-product-schema" type=',1)
                             +trail((ar,route)),cover)
        doc=re.sub(r'<script defer src="/assets/basin-list-navigation-[a-f0-9]+\.js"></script>\n?', "",doc)
        dest=out/slug/"index.html"
        dest.parent.mkdir()
        dest.write_text(enhance(doc))

    present = {kind for _, kinds, _ in cards for kind in kinds}
    listing_cards, listing_routes = clearance_listing_cards(cards)
    # The source list is the owner's chosen display order, newest batches first.
    options = '<option value="all">كل القطع</option>' + "".join(
        f'<option value="{kind}">{name}</option>'
        for kind, name in LISTING_KINDS.items() if kind in present
    )
    listing=(f'<section class="panel" id="clearance"><header class="cabinet-heading">'
             '<h1 data-screen-heading>تصفية مختارات <bdi lang="en" dir="ltr">SAAD</bdi></h1>'
             f'<p class="clearance-policy">{escape(NOTE)}</p></header>'
             f'<div class="clearance-toolbar"><p class="clearance-note">{escape(STOCK_NOTE)}</p>'
             '<label class="clearance-picker" data-clearance-picker hidden>'
             '<span class="clearance-announce">فرز حسب نوع القطعة</span>'
             f'<select data-clearance-filter aria-controls="clearance-gallery">{options}</select>'
             '<svg aria-hidden="true" viewBox="0 0 16 16" fill="none" stroke="currentColor" '
             'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="m3 6 5 5 5-5"/></svg>'
             '</label></div><p class="clearance-announce" role="status" data-clearance-status></p>'
             f'<div class="cabinet-gallery" id="clearance-gallery" data-clearance-gallery>'
             f'{listing_cards}</div></section>')
    collection=schema_tag({"@type":"CollectionPage","url":BASE+ROUTE,"name":TITLE_AR,
                           "alternateName":TITLE_EN,"description":NOTE,
                           "mainEntity":{"@type":"ItemList","numberOfItems":len(listing_routes),
                           "itemListElement":[{"@type":"ListItem","position":position,"url":BASE+route}
                                              for position,route in enumerate(listing_routes,1)]}})
    doc=personalize_head(replace_once(template,get_panel(template,"basin-mixers"),listing),ROUTE,
                         f"{TITLE_AR} | {TEAM}",NOTE,collection+trail())
    destination=out/"clearance/index.html"
    destination.parent.mkdir(exist_ok=True)
    listing_css = asset(out,"saad-clearance-listing.css",(MEDIA/"listing.css").read_bytes())
    listing_js = asset(out,"saad-clearance-filter.js",(MEDIA/"filter.js").read_bytes())
    doc = replace_once(doc,'<meta charset="utf-8">', '<meta charset="utf-8">\n'
                       f'<link rel="stylesheet" href="{listing_css}">\n'
                       f'<script defer src="{listing_js}"></script>')
    destination.write_text(enhance(doc))

    main=replace_once(catalog,"const products = {","const products = {"+
                      "".join(f'\n  "{slug}": {dump(record)},' for slug,record in records.items()))
    main=replace_once(main,'function paintHolidayUnitPrice(output, text, original, product) {',
                      r"""function paintClearanceAmount(output, text) {
  const match = /^(\$)([0-9,]+)(\.[0-9]{2})?$/.exec(text);
  output.classList.toggle("clearance-formatted-price", Boolean(match));
  if (!match) {
    output.textContent = text;
    return;
  }
  const parts = [match[1], match[2], match[3] || ".00"];
  if (output.textContent === parts.join("") && output.children.length === 3 &&
      output.firstElementChild.matches(".clearance-price-currency")) return;
  output.replaceChildren(...["currency", "dollars", "cents"].map((kind, index) => {
    const part = document.createElement("span");
    part.className = "clearance-price-" + kind;
    part.textContent = parts[index];
    return part;
  }));
}
function paintHolidayUnitPrice(output, text, original, product) {""")
    main=replace_once(main,'    paintHolidayUnitPrice(unitPriceOutput, priceText, pendingPrice ? null : originalUnitPrice(product, orderColor()), product);',
                      '''    if (screen.hasAttribute("data-clearance-product")) paintClearanceAmount(unitPriceOutput, priceText);
    else paintHolidayUnitPrice(unitPriceOutput, priceText, pendingPrice ? null : originalUnitPrice(product, orderColor()), product);''')
    main=replace_once(main,'    cartTotal.textContent = money(quantity * unitPrice(product, orderColor()));',
                      '''    const buttonAmount = money(quantity * unitPrice(product, orderColor()));
    if (screen.hasAttribute("data-clearance-product")) paintClearanceAmount(cartTotal, buttonAmount);
    else cartTotal.textContent = buttonAmount;''')
    main=replace_once(main,'  if (id === "joyou-kitchen-mixer") {',
                      '''  if (screen.querySelector("[data-clearance-finishes]")) {
    choices.find(choice => choice.dataset.color === requestedFinish)?.click();
  }
  if (id === "joyou-kitchen-mixer") {''')
    main=replace_once(main,'const categoryScreens = new Set([','const categoryScreens = new Set(["clearance", ')
    main=replace_once(main,'back.href = parent === "collections" ? "/collections/" :',
                      'back.href = parent === "clearance" ? "/clearance/" : parent === "collections" ? "/collections/" :')
    main=replace_once(main,'  back.setAttribute("aria-label", parent ===',
                      '  if (active === "clearance") back.href = "/collections/#clearance-preview";\n  back.setAttribute("aria-label", parent ===')
    main=replace_once(main,'  let total = 0, original = 0, count = 0;',
                      """  if (cart.some(item => products[itemProduct(item)].category === "clearance")) {
    const note = document.createElement("p");
    note.className = "clearance-cart-note";
    note.textContent = "كمية محدودة.";
    container.append(note);
  }
  let total = 0, original = 0, count = 0;""")
    new_catalog=asset(out,"storefront-catalog.js",main.encode())
    share_entries=escape(dump(share)[1:-1],quote=True)
    for page in out.rglob("index.html"):
        document=page.read_text()
        revised=document
        if CATALOG.search(document) and old_catalog in document:
            revised=revised.replace(old_catalog,new_catalog).replace('data-share-pages="{','data-share-pages="{'+share_entries+',',1)
        # Qualify the storewide banner without changing the sale on eligible goods.
        revised=revised.replace('class="holiday-banner-scope">حسم على جميع منتجات سعد',
                                'class="holiday-banner-scope">حسم على منتجات <bdi lang="en" dir="ltr">SAAD</bdi>')
        if revised!=document:
            page.write_text(revised)

    home=out/"index.html"
    page=home.read_text()
    teaser_source=Path(__file__).with_name("showcase")/"saad-clearance-mixers.jpg"
    teaser_photo=asset(out,"saad-clearance-mixers.jpg",teaser_source.read_bytes())
    teaser_inner=CARD.split("<summary>",1)[1].split("</summary>",1)[0].replace("قيد التجهيز","أسعار نهائية")
    teaser_inner=replace_once(teaser_inner,'<svg class="saad-clearance-teaser__chevron"',
                              f'<img class="saad-clearance-teaser__photo" src="{teaser_photo}" width="702" height="817" alt="" loading="lazy" decoding="async">\n    <svg class="saad-clearance-teaser__chevron"')
    active_card=('<a class="saad-clearance-teaser" id="clearance-preview" href="/clearance/">' + teaser_inner+"</a>")
    home.write_text(enhance(replace_once(page,CARD,active_card)))
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap=out/"sitemap.xml"
    tree=ET.parse(sitemap)
    for path in [ROUTE,*routes]:
        ET.SubElement(ET.SubElement(tree.getroot(),f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+path
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
