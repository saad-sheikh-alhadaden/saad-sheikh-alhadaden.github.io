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

MEDIA = Path(__file__).with_name("clearance-stock")
ROUTE = "/clearance/"
TITLE_AR = "تصفية مختارات SAAD"
TITLE_EN = "SAAD Clearance"
NOTE = "أسعار التصفية نهائية ولا تُجمع مع عروض أخرى."
STOCK_NOTE = "كمية محدودة."
LISTING_KINDS = {
    "basin": "خلاطات مغاسل",
    "bath": "خلاطات حمّام",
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
 display:flex; align-items:center; gap:11px; min-height:74px; padding:11px 14px;
 text-decoration:none; box-sizing:border-box;
}
#home a.saad-clearance-teaser:has(.saad-clearance-teaser__photo) { min-height:94px; gap:clamp(7px,2.1vw,11px); }
#home a.saad-clearance-teaser .saad-clearance-teaser__photo {
 display:block; flex:none; width:clamp(54px,19%,82px); height:auto;
 aspect-ratio:702/817; object-fit:contain; border-radius:8px;
}
#home a.saad-clearance-teaser:focus-visible {outline:2px solid #efcfa5; outline-offset:3px;}
#home a.saad-clearance-teaser .saad-clearance-teaser__chevron {transform:rotate(90deg);}
#clearance .clearance-note {max-width:38ch; margin:.35rem auto 0;color:#e3c9a6;font-size:.92rem;line-height:1.55;text-align:center;}
#clearance .cabinet-gallery {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));align-items:stretch;}
@media (max-width:560px) {
 #clearance .cabinet-gallery {gap:clamp(5px,1.8vw,9px);}
 #clearance .cabinet-gallery .clearance-copy {padding:.45rem .37rem .55rem;gap:3px;}
 #clearance .clearance-copy strong {font-size:clamp(.72rem,3.05vw,.88rem);line-height:1.35;}
 #clearance .clearance-copy small {font-size:clamp(.65rem,2.7vw,.76rem);line-height:1.35;}
 #clearance .clearance-price {font-size:clamp(.95rem,4vw,1.15rem);}
}
#clearance .cabinet-gallery > a.hero {display:flex;flex-direction:column;min-width:0;}
#clearance .clearance-copy {display:flex;flex:1;flex-direction:column;gap:4px;padding:.65rem .65rem .75rem;}
#clearance .clearance-copy strong, #clearance .clearance-copy small {overflow-wrap:anywhere;}
#clearance .clearance-price {align-self:flex-end;margin-top:auto;padding-top:.28rem;}
#clearance .clearance-copy small {color:#bfb09e;}
#clearance .clearance-price {color:#ffe0aa;font-size:clamp(1.05rem,5vw,1.35rem);font-weight:750;}
section[data-clearance-product] .clearance-note {
 color:#735632; border:1px solid #bba382; width:fit-content;
 border-radius:999px; padding:.25rem .65rem; margin:.5rem 0; font-size:.78rem;
}
section[data-clearance-product] .qty[hidden] {display:none!important;}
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
 display:flex;align-items:center;gap:.45rem;margin:.5rem 0 .85rem;
}
section[data-clearance-product] .clearance-color .goccia-swatch {
 display:inline-flex;flex-direction:row;align-items:center;gap:.35rem;
 padding:0;min-height:0;border:0;box-shadow:none;background:none;min-width:0;color:#30271b;font-size:.78rem;
}
section[data-clearance-product] .clearance-color .goccia-dot {
 display:block;width:.85rem;height:.85rem;margin:0;border:1px solid #756858;box-shadow:none;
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


def clearance_price(raw):
    # Whole-dollar inputs are source amounts, not already-discounted outputs.
    # An explicitly fractional price is preserved and cannot be adjusted twice.
    if type(raw) not in (int, Decimal):
        raise ValueError("Clearance requires a positive price in USD")
    amount = Decimal(raw)
    cent = Decimal("0.01")
    if not amount.is_finite() or amount <= 0 or amount != amount.quantize(cent):
        raise ValueError("Clearance requires a positive price with at most two decimal places")
    return amount - cent if amount == amount.to_integral_value() else amount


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
        amount = clearance_price(base_price)
        price = float(amount)  # JSON numeric value for the cart, structured data and quote.
        price_label = f"{amount:.2f}"
        dollars, cents = price_label.split(".")
        route=f"/{slug}/"
        if not slug.startswith("clearance-") or route in routes or (out/slug).exists():
            raise ValueError(f"Bad or duplicate clearance route {route}")
        routes.append(route)
        source=row["photo"]
        cover=asset(out,source,(MEDIA/source).read_bytes())
        paint=None if pattern else (PAINT.get(color) or {"WHITE":"#fff","BLACK BRONZE":"linear-gradient(130deg,#232326 70%,#b77d60 74%,#30282a 84%)", "BLUE":"linear-gradient(135deg,#10264f,#3985ce,#183968)", "ROSE GOLD":"linear-gradient(135deg,#a65e49,#f9c0a3,#ba7660)", "GOLD":"linear-gradient(135deg,#9a651e,#ffe2a0,#b78736)", "CHROME AND GOLD":"linear-gradient(112deg,#9aa0a4 10%,#f4f4f3 44%,#a17028 48%,#ffdb85 73%,#9e6d24)", "ANTIQUE BLACK":"linear-gradient(130deg,#232222 73%,#95694e 75%,#232222 84%)", "SATIN":"linear-gradient(125deg,#716960,#d7ccbc,#a49786)", "BRUSHED ROSE GOLD":"linear-gradient(125deg,#884e42,#e7a58d,#b56c5b)"}[color])
        share[slug]={"path":route,"title":f"{ar} | {TEAM}","label":"مشاركة المنتج"}
        records[slug]={
            "name":f"{ar} · {en}","listLabel":f"{ar} · {en}","listPath":route,
            "listOrder":70+order/10,"search":f"{TITLE_AR} {ar} {en} {color}",
            "category":"clearance","price":price,"finalClearancePrice":True,"maxOrderQuantity":1,
            "defaultColor":color,"images":{color:cover},"favoriteKey":f"saad-{slug}-favorite",
        }
        kinds = listing_kinds(row)
        kind_tags = " ".join(kinds)
        cards.append((kinds, f'<a class="hero mixer-product" href="{route}" data-clearance-kind="{kind_tags}"><img width="790" height="988" '
                     f'src="{cover}" alt="{escape(ar)}" loading="lazy" decoding="async">'
                     f'<div class="clearance-copy"><strong>{escape(ar)}</strong>'
                     '<div class="clearance-price-block"><span class="clearance-price-caption">سعر التصفية</span>'
                     f'<bdi class="clearance-price" dir="ltr"><span class="clearance-price-currency">$</span>'
                     f'<span class="clearance-price-dollars">{dollars}</span>'
                     f'<span class="clearance-price-cents">.{cents}</span></bdi></div>'
                     f'<small><bdi lang="en" dir="ltr">{escape(en)}</bdi></small>{card_spec}</div></a>'))

        shell_slug="basin-ff-2020-5" if origin=="Italy" else "basin-ch-030"
        shell=(out/shell_slug/"index.html").read_text()
        panel=get_panel(shell,shell_slug)
        updated=replace_once(panel,f'id="{shell_slug}" data-basin-height-parent="/basin-mixers/short/"',
                             f'id="{slug}" data-clearance-product')
        updated,n=re.subn(r'<img\b[^>]*fetchpriority="high">',lambda _:
                          f'<img width="790" height="988" src="{cover}" alt="{escape(ar)} · {color}" decoding="async" fetchpriority="high">',
                          updated,count=1)
        if n!=1:
            raise ValueError(f"Missing clearance cover placeholder: {slug}")
        updated=re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)',lambda m:m[1]+
            f'<button type="button" data-gallery-color="{color}" data-gallery-src="{cover}" data-width="790" data-height="988" '
            f'aria-label="{escape(ar)} · {color}" aria-pressed="true"><img width="790" height="988" src="{cover}" '
            'alt="" loading="lazy" decoding="async"></button>'+m[2],updated,count=1,flags=re.S)
        updated=re.sub(r'<p class="category">.*?</p>',f'<p class="category"><a href="{ROUTE}">{TITLE_AR}</a></p>',updated,count=1,flags=re.S)
        updated=re.sub(r'(<h1 data-screen-heading>).*?</h1>',lambda m:m[1]+escape(ar)+'</h1>',updated,count=1,flags=re.S)
        updated=re.sub(r'(<p class="product-model-name"[^>]*><bdi[^>]*>).*?</bdi>',lambda m:m[1]+escape(en)+'</bdi>',updated,count=1,flags=re.S)
        updated=re.sub(r'(aria-label="إضافة )[^"]+(")',lambda m:m[1]+escape(en)+" إلى المفضّلة"+m[2],updated,count=1)
        updated=re.sub(r'<p class="price-tag">.*?</p>',lambda _:
                       '<p class="price-tag clearance-formatted-price" dir="ltr">'
                       '<span class="clearance-price-currency">$</span>'
                       f'<span class="clearance-price-dollars">{dollars}</span>'
                       f'<span class="clearance-price-cents">.{cents}</span></p>'
                       f'<p class="clearance-note">{NOTE} {STOCK_NOTE}</p>',updated,count=1)
        updated=re.sub(r'(<button class="action" data-add-cart[^>]*>).*?</button>',lambda m:
                       f'{m[1]}أضف إلى السلة — ${price_label}</button>',updated,count=1,flags=re.S)
        updated=re.sub(r'<p class="product-description">.*?</p>',lambda _:
                       f'<p class="product-description">{escape(description)}</p>',updated,count=1,flags=re.S)
        swatch=(f'<div class="clearance-color"><span>اللون:</span><div class="goccia-swatches">'
                f'<button type="button" class="goccia-swatch" data-color="{color}" style="--store-finish:{paint}" '
                f'aria-pressed="true"><span class="goccia-dot" aria-hidden="true"></span><bdi lang="en" dir="ltr">{color}</bdi></button></div></div>')
        if pattern:
            swatch=(f'<div class="clearance-color"><span>النقشة:</span>'
                    f'<span>{escape(pattern)}</span></div>')
        if size:
            swatch+=f'<p class="clearance-size">القطر: {size_label}</p>'
        updated,n=re.subn(r'<div class="basin-batch-colors[^"]*">.*?</div></div>',lambda _:swatch,updated,count=1,flags=re.S)
        if n!=1:
            raise ValueError(f"Missing clearance color placeholder: {slug}")
        product_schema={"@type":"Product","url":BASE+route,"name":ar,"alternateName":en,
                        "description":description,"sku":row["model"],"image":[BASE+cover],"color":color,
                        "offers":{"@type":"Offer","url":BASE+route,"price":price,"priceCurrency":"USD"}}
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

    present = {kind for kinds, _ in cards for kind in kinds}
    # The source list is the owner's chosen display order, newest batches first.
    options = '<option value="all">كل القطع</option>' + "".join(
        f'<option value="{kind}">{name}</option>'
        for kind, name in LISTING_KINDS.items() if kind in present
    )
    listing=(f'<section class="panel" id="clearance"><header class="cabinet-heading">'
             '<h1 data-screen-heading>تصفية مختارات <bdi lang="en" dir="ltr">SAAD</bdi></h1></header>'
             '<div class="clearance-toolbar"><p class="clearance-note">أسعار نهائية · كمية محدودة</p>'
             '<label class="clearance-picker" data-clearance-picker hidden>'
             '<span class="clearance-announce">فرز حسب نوع القطعة</span>'
             f'<select data-clearance-filter aria-controls="clearance-gallery">{options}</select>'
             '<svg aria-hidden="true" viewBox="0 0 16 16" fill="none" stroke="currentColor" '
             'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="m3 6 5 5 5-5"/></svg>'
             '</label></div><p class="clearance-announce" role="status" data-clearance-status></p>'
             f'<div class="cabinet-gallery" id="clearance-gallery" data-clearance-gallery>'
             f'{"".join(card for _, card in cards)}</div></section>')
    collection=schema_tag({"@type":"CollectionPage","url":BASE+ROUTE,"name":TITLE_AR,
                           "alternateName":TITLE_EN,"description":NOTE,
                           "mainEntity":{"@type":"ItemList","numberOfItems":len(routes),
                           "itemListElement":[{"@type":"ListItem","position":position,"url":BASE+route}
                                              for position,route in enumerate(routes,1)]}})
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
    main=replace_once(main,'  return holidayUnitPrice(originalUnitPrice(product, color));',
                      '  const original = originalUnitPrice(product, color);\n  return product.finalClearancePrice ? original : holidayUnitPrice(original);')
    main=replace_once(main,'pendingPrice ? null : originalUnitPrice(product, orderColor())',
                      'pendingPrice || product.finalClearancePrice ? null : originalUnitPrice(product, orderColor())')
    main=replace_once(main,'function paintHolidayUnitPrice(output, text, original) {',
                      r"""function paintClearanceAmount(output, text) {
  const match = /^(\$)([0-9,]+)(\.[0-9]{2})$/.exec(text);
  output.classList.toggle("clearance-formatted-price", Boolean(match));
  if (!match) {
    output.textContent = text;
    return;
  }
  if (output.textContent === text && output.children.length === 3 &&
      output.firstElementChild.matches(".clearance-price-currency")) return;
  output.replaceChildren(...["currency", "dollars", "cents"].map((kind, index) => {
    const part = document.createElement("span");
    part.className = "clearance-price-" + kind;
    part.textContent = match[index + 1];
    return part;
  }));
}
function paintHolidayUnitPrice(output, text, original) {""")
    main=replace_once(main,'    paintHolidayUnitPrice(unitPriceOutput, priceText, pendingPrice || product.finalClearancePrice ? null : originalUnitPrice(product, orderColor()));',
                      '''    if (screen.hasAttribute("data-clearance-product")) paintClearanceAmount(unitPriceOutput, priceText);
    else paintHolidayUnitPrice(unitPriceOutput, priceText, pendingPrice || product.finalClearancePrice ? null : originalUnitPrice(product, orderColor()));''')
    main=replace_once(main,'    cartTotal.textContent = money(quantity * unitPrice(product, orderColor()));',
                      '''    const buttonAmount = money(quantity * unitPrice(product, orderColor()));
    if (screen.hasAttribute("data-clearance-product")) paintClearanceAmount(cartTotal, buttonAmount);
    else cartTotal.textContent = buttonAmount;''')
    main=replace_once(main,'holidayPricingActive ? holidaySchemaPrices(initialProductData)',
                      'holidayPricingActive && !product.finalClearancePrice ? holidaySchemaPrices(initialProductData)')
    main=replace_once(main,'const categoryScreens = new Set([','const categoryScreens = new Set(["clearance", ')
    main=replace_once(main,'back.href = parent === "collections" ? "/collections/" :',
                      'back.href = parent === "clearance" ? "/clearance/" : parent === "collections" ? "/collections/" :')
    main=replace_once(main,'  back.setAttribute("aria-label", parent ===',
                      '  if (active === "clearance") back.href = "/#clearance-preview";\n  back.setAttribute("aria-label", parent ===')
    main=replace_once(main,'  for (const button of screen.querySelectorAll("[data-quantity-change]")) {\n    button.addEventListener',
                      '  if (product.maxOrderQuantity === 1) {\n    quantityLabel.textContent = "قطعة واحدة فقط";\n    quantityControls.hidden = true;\n  }\n  for (const button of screen.querySelectorAll("[data-quantity-change]")) {\n    button.addEventListener')
    main=replace_once(main,'Math.min(99, Math.max(1, quantity + Number(button.dataset.quantityChange)))',
                      'Math.min(product.maxOrderQuantity ?? 99, Math.max(1, quantity + Number(button.dataset.quantityChange)))')
    main=replace_once(main,'  if (entry) entry.qty += quantity;',
                      """  if (products[id].maxOrderQuantity === 1) {
    if (!entry) cart.push({product: id, color, qty: 1});
    persistCart();
    renderCart();
    return {product: products[id], color, quantity: 1, alreadyPresent: !!entry};
  }
  if (entry) entry.qty += quantity;""")
    main=replace_once(main,'"الطقم موجود بالسلة" : "أُضيف إلى السلة"',
                      '(product.maxOrderQuantity === 1 ? "القطعة موجودة بالسلة" : "الطقم موجود بالسلة") : "أُضيف إلى السلة"')
    main=replace_once(main,'    const button = document.createElement("button");\n    button.type = "button";\n    button.dataset.cartQuantityChange',
                      '    const button = document.createElement("button");\n    button.type = "button";\n    button.dataset.cartQuantityChange')
    main=replace_once(main,'  group.append(label, step(-1, "−", "إنقاص الكمية"), value, step(1, "+", "زيادة الكمية"));',
                      '  if (product.maxOrderQuantity === 1) group.append(label, value);\n  else group.append(label, step(-1, "−", "إنقاص الكمية"), value, step(1, "+", "زيادة الكمية"));')
    main=replace_once(main,'const persistCart = () => {',
                      """const limitedSeen = new Set();
cart = cart.filter(item => {
  const id = itemProduct(item);
  if (products[id].maxOrderQuantity !== 1) return true;
  if (limitedSeen.has(id)) return false;
  limitedSeen.add(id);
  item.qty = 1;
  return true;
});
const persistCart = () => {""")
    main=replace_once(main,'  let total = 0, original = 0, count = 0;',
                      """  if (cart.some(item => products[itemProduct(item)].maxOrderQuantity === 1)) {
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
