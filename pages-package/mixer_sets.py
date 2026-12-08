"""Publish coordinated mixer families without changing the sale unit of their pieces."""

from html import escape
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from goccia_products import BASE, CATALOG, TEAM, dump, get_panel, personalize_head, replace_once, schema_tag
from home_showcase import asset
from stock_availability import OUT_OF_STOCK

MEDIA = Path(__file__).with_name("mixer-sets")
COLLECTION = "/mixer-sets/"
FINISH = "CHROME"
PRICE = 75
WARRANTY = "كفالة 5 سنوات على جميع موديلات القسم، مع تبديل خلال أول سنتين."
DESCRIPTION = (
    "أربع خلاطات بتصميم موحّد يجمع خطوطاً مستقيمة وزوايا مربّعة وفتحة مميّزة بالمقبض، بلون كروم لامع. "
    "التصميم مستوحى من GROHE Eurocube."
)
PIECES = (
    ("bath", "خلاط بانيو", "Eurocube Bath Mixer", "خلاط بانيو جداري من مجموعة يورو كيوب، بمقبض هندسي ومصب مستقيم بلون كروم لامع."),
    ("bidet", "خلاط تواليت", "Eurocube Bidet Mixer", "خلاط تواليت جداري من مجموعة يورو كيوب، بجسم مستطيل ومقبض هندسي بلون كروم لامع."),
    ("basin", "خلاط مغسلة MINI", "Eurocube Basin Mixer", "خلاط مغسلة MINI من مجموعة يورو كيوب. جسم هندسي ومصب مستقيم بلون كروم لامع."),
    ("kitchen", "خلاط مجلى MINI", "Eurocube Kitchen Mixer", "خلاط مجلى MINI من مجموعة يورو كيوب، بتصميم شكّ ورقبة مربّعة بلون كروم لامع."),
)

MILANO = (
    "milano", "ميلانو", "BLACK AND ROSE GOLD", "Black & Rose Gold", "أسود وروز غولد", 250, "Italy",
    "ثلاث خلاطات إيطالية تجمع بين جسم أسود هادئ ومقبض روز غولد بفتحة طولية. "
    "لغة تصميم واحدة للبانيو والتواليت والمغسلة، بتفاصيل تناسب وظيفة كل قطعة.",
    "السعر موحّد للقطع الثلاث. اختر القطعة لعرض تفاصيلها وإضافتها إلى السلة.",
    (
        ("bath", "خلاط حمّام", "Milano Bath Mixer",
         "خلاط حمّام جداري يجمع الأسود مع مقبض روز غولد. الرقبة المتحرّكة بتتحكّم بمخرج المي: لما تفتحها، بتنزل المي من المصبّ. ولما تسكّرها لجوا، بتتحوّل المي للسماعة اليدوية أو لنظام الشاور المركّب.", 4),
        ("bidet", "خلاط تواليت", "Milano Bidet Mixer",
         "خلاط تواليت جداري بجسم أسود مستقيم ومقبض روز غولد بفتحة طولية، مع مخرج سفلي لخرطوم الشطّاف.", 2),
        ("basin", "خلاط مغسلة MINI", "Milano MINI Basin Mixer",
         "خلاط مغسلة ميني بجسم أسود هادئ، يحدّده إطار روز غولد عند القاعدة ومقبض طويل مفتوح. يجمع التصميم بين خطوط واضحة وحواف ناعمة.", 3),
    ),
)
GERMAN_PIECES = (
    ("bath", "خلاط بانيو", "German Bath Mixer",
     "خلاط بانيو جداري بمصبّ مسطّح ومقبض واحد. بار الدوش الدبل الظاهر بالصورة إضافة اختيارية تُطلب بشكل منفصل، وغير مشمول بسعر الخلاط.", 1),
    ("bidet", "خلاط تواليت", "German Bidet Mixer",
     "خلاط تواليت جداري بمقبض مسطّح ومخرج للنبريش. الشطّافة الظاهرة بالصورة إضافة منفصلة تشمل الشطّافة والقاعدة والنبريش.", 1),
    ("basin", "خلاط مغسلة", "German Basin Mixer",
     "خلاط مغسلة بجسم متدرّج الحواف ومصبّ مستقيم يوازي المقبض. فيك تضيف صبّاب POP-UP بنفس اللون، وبيتحاسب بشكل منفصل.", 1),
    ("bar", "بار دوش دبل", "German Double Shower Bar",
     "بار دوش دبل برأس مطري مربّع وسماعة يدوية. يُباع منفرداً؛ خلاط البانيو الظاهر بالصورة غير مشمول.", 1),
    ("sprayer", "طقم شطّافة", "Bidet Sprayer Set",
     "شطّافة مع القاعدة الجدارية والنبريش بنفس اللون. تُباع منفردة؛ خلاط التواليت الظاهر بالصورة غير مشمول.", 1),
)
GERMAN = (
    ("german-brushed-gold", "BRUSHED GOLD", "براش غولد"),
    ("german-gray", "GRAY", "رمادي"),
)
ADD_ON_KEYS = {"bath": "bar", "bidet": "sprayer", "basin": "pop-up-basin-drain"}
ADD_ON_PRICES = {"bar": 100, "sprayer": 50}
ADD_ON_IMAGE = {"bar": "bath", "sprayer": "bidet"}
FAMILIES = (
    ("eurocube", "يورو كيوب", FINISH, "CHROME", "كروم", PRICE, "China", DESCRIPTION,
     "السعر موحّد للقطع الأربع. اختر القطعة لعرض تفاصيلها وإضافتها إلى السلة.",
     tuple((*piece, 1) for piece in PIECES)),
    MILANO,
)
FAMILIES += tuple(
    (key, "خلاط ألماني", finish, finish, finish_ar, 150, "Germany",
     f"خلاطات بانيو وتواليت ومغسلة بلون {finish_ar}. القطع تُطلب منفردة، ولكل خلاط إضافة اختيارية بتناسق مع لونه.",
     "اختر القطعة، وإذا بتحب كمّلها بالإضافة المطابقة للون. أسعار الإضافات منفصلة عن أسعار الخلاطات.",
     GERMAN_PIECES)
    for key, finish, finish_ar in GERMAN
)

CSS = """
.mixer-set-heading{padding:1.55rem 1rem 1rem;text-align:center}
.mixer-set-heading h1{margin:0 0 .4rem;color:#fcf1e0;font-size:clamp(1.5rem,5.6vw,2.1rem)}
.mixer-set-kicker{display:block;color:#dbb68c;font-size:.95rem;margin-bottom:.6rem}
.mixer-set-summary{max-width:62ch;margin:.5rem auto;color:#d9c6af;line-height:1.65}
.mixer-set-grid{margin:0 auto 1.5rem;max-width:820px;padding:0 14px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;align-items:stretch}
.mixer-set-card{display:flex;flex-direction:column;min-width:0;overflow:hidden;border:1px solid #816448;border-radius:13px;
 background:#251d16;color:#fbecdc;text-decoration:none}
.mixer-set-card:focus-visible{outline:2px solid #efcfa5;outline-offset:3px}
.mixer-set-card > img{display:block;width:100%;height:auto;aspect-ratio:790/988;object-fit:cover}
.mixer-set-card .mixer-product-copy{display:grid;gap:4px;padding:.7rem .75rem;line-height:1.4;margin:0;text-align:start}
.mixer-set-card strong{font-size:clamp(.85rem,3.8vw,1.12rem)}
.mixer-set-card small{color:#d7ba99;font-size:.73rem}
.mixer-set-card .mixer-set-price{color:#f1d0a6;font-weight:650;font-size:.85rem}
.mixer-set-grid--index .mixer-set-card{max-width:340px;width:100%;justify-self:center}
.mixer-set-card .mixer-set-brand{width:clamp(58px,19vw,90px);height:auto;max-height:34px;object-fit:contain;justify-self:start}
.mixer-set-heading .mixer-set-brand{width:105px;height:auto;max-height:44px;object-fit:contain;margin:.2rem 0 .45rem}
.mixer-set-finish-label{color:#725637;margin:.55rem 0 .75rem;font-size:.9rem}
.mixer-set-finish-label bdi{margin-inline-start:.35rem;font-weight:700}
.mixer-set-rejoin{margin:1rem 0 0;font-size:.87rem}
.mixer-set-rejoin a{text-underline-offset:.2em}
.mixer-bar-choice{min-inline-size:0;margin:.8rem 0 .65rem;padding:0;border:0;text-align:start}
.mixer-bar-choice legend{padding:0 0 .45rem;font-weight:720;color:#45301b}
.mixer-bar-choice-options{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.5rem}
.mixer-bar-choice label{display:flex;align-items:flex-start;gap:.45rem;padding:.68rem .53rem;
 min-height:2.55rem;border:1px solid #bba482;border-radius:.68rem;background:#fff9ee;color:#392919;cursor:pointer;font-size:.85rem}
.mixer-bar-choice input{margin:.19rem 0 0;accent-color:#765431;flex:none}
.mixer-bar-choice label:has(input:checked){border-color:#765431;background:#ede1ca}
.mixer-bar-choice label:has(input:disabled){opacity:.6;cursor:not-allowed}
.mixer-bar-choice label span{display:grid;gap:.15rem}
.mixer-bar-choice small{font-size:.76rem;color:#705439;line-height:1.35}
.mixer-bar-choice-details{display:block;margin:.42rem 0 0;font-size:.76rem;color:#624a31}
.mixer-bar-choice-details a{color:inherit;text-underline-offset:.2em}
@media(max-width:335px){.mixer-bar-choice-options{grid-template-columns:1fr}}
.mixer-set-addon{display:grid;grid-template-columns:1fr auto;align-items:center;gap:.45rem .7rem;
 padding:.8rem;margin:1rem 0;border:1px solid #bca27b;border-radius:12px;background:#faf3e6;color:#332619}
.mixer-set-addon a{color:inherit;text-underline-offset:.2em}
.mixer-set-addon small{grid-column:1/-1;color:#624a31}
.mixer-set-addon button{border:1px solid #8b6a43;border-radius:8px;padding:.55rem .65rem;
 background:#32261b;color:#fff4e5;cursor:pointer;font:inherit;text-align:center}
.mixer-set-addon button:disabled{opacity:.6;cursor:not-allowed}
.mixer-set-addon .addon-status{grid-column:1/-1;font-size:.81rem}
.mixer-set-addon .addon-status:empty{display:none}

.mixer-set-card .mixer-set-origin{color:#e2c29d;letter-spacing:.035em;text-align:start}
.mixer-set-warranty{max-width:62ch;margin:.7rem auto 1.2rem;padding:0 1rem;text-align:center;color:#dbb68c;font-size:.88rem;line-height:1.55}
.product-copy .mixer-set-warranty,.mixer-set-warranty--product{margin:1rem 0 0;padding:.75rem 0 0;text-align:start;color:#725637;border-top:1px solid #c8ae8a}
"""


def write(out, route, html):
    folder = out / route.strip("/")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(html, encoding="utf-8")


def breadcrumbs(items):
    return schema_tag({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": BASE + route}
        for i, (label, route) in enumerate((("الرئيسية", "/"), ("أطقم خلاطات", COLLECTION), *items), 1)
    ]})


def card(route, photo, title, caption, price=None):
    if price is None:
        cost = ""
    else:
        cost = f'<span class="mixer-set-price"><bdi dir="ltr">${price}</bdi> <small>للقطعة</small></span>'
    return (
        f'<a class="mixer-set-card mixer-product" href="{route}"><img width="790" height="988" '
        f'src="{photo}" alt="{escape(title)}" loading="lazy" decoding="async">'
        f'<div class="mixer-product-copy"><strong>{escape(title)}</strong>{caption}{cost}</div></a>'
    )


POPUP_VARIANTS = {
    "BRUSHED GOLD": ("brushed-gold", "ذهبي مفرّش"),
    "GRAY": ("gray", "رمادي"),
}
POPUP_SLUG = "pop-up-basin-drain"


def popup_variant_pages(out):
    original = (out / POPUP_SLUG / "index.html").read_text()
    panel = get_panel(original, POPUP_SLUG)
    stem = "/assets/pop-up-basin-drain-"
    for finish, (key, label) in POPUP_VARIANTS.items():
        photo = f"{stem}{key}-charcoal.webp"
        if not (out / photo.lstrip("/")).exists():
            raise ValueError(f"Missing POP-UP finish photo: {finish}")
        changed = replace_once(panel, f'id="{POPUP_SLUG}"',
                               f'id="{POPUP_SLUG}" data-mixer-start-finish="{finish}"')
        changed = replace_once(changed, f'src="{stem}chrome-charcoal.webp"', f'src="{photo}"')
        changed = re.sub(r'(src="' + re.escape(photo) + r'" alt=")[^"]*',
                         lambda m: m[1]+f'صباب تصريف مغسلة كبس · {label}', changed, count=1)
        def selected(m):
            button, color = m[0], m[1]
            return re.sub(r'aria-pressed="(?:true|false)"',
                          f'aria-pressed="{str(color == finish).lower()}"', button, count=1)
        changed = re.sub(r'<button\b[^>]*\bdata-color="([^"]+)"[^>]*>', selected, changed)
        page = replace_once(original, panel, changed)
        page = re.sub(r'(<link\b[^>]*rel="preload"[^>]*href=")' + re.escape(stem+"chrome-charcoal.webp")+r'"',
                      lambda m:m[1]+photo+'"', page)
        # Both routes keep the original canonical page and the same catalog SKU.
        write(out, f"/{POPUP_SLUG}/{key}/", page)


def bath_bar_choice(family_key, finish):
    add_on = f"{family_key}-bar"
    name = f"{family_key}-order-choice"
    return (f'<fieldset class="mixer-bar-choice" data-mixer-bar-choice="{add_on}" data-addon-finish="{finish}">'
            '<legend>كيف بتحب تطلب الخلاط؟</legend><div class="mixer-bar-choice-options">'
            f'<label><input type="radio" name="{name}" value="mixer" required>'
            '<span><strong>الخلاط فقط</strong><small>بدون بار الدوش</small></span></label>'
            f'<label><input type="radio" name="{name}" value="with-bar" required>'
            '<span><strong>الخلاط مع بار الدوش</strong><small data-mixer-bar-price>بار من نفس اللون</small></span></label>'
            '</div><small class="mixer-bar-choice-details">'
            f'<a href="/{add_on}/">تفاصيل البار</a> · إذا اخترته، بيظهر كسطر مستقل بالسلة.</small></fieldset>')


def install_mixer_choice_hooks(main):
    hook = '  purchaseCard.append(purchaseRow, addButton);'
    main = replace_once(main, hook, hook + """
  const mixerBarChoice = screen.querySelector("[data-mixer-bar-choice]");
  if (mixerBarChoice) addButton.before(mixerBarChoice);
  const selectedMixerOrder = () => mixerBarChoice?.querySelector("input:checked")?.value;
  const mixerBarPrice = () => {
    if (!mixerBarChoice) return null;
    const barId = mixerBarChoice.dataset.mixerBarChoice;
    const finish = mixerBarChoice.dataset.addonFinish;
    const bar = products[barId];
    return bar && Number.isFinite(bar.prices?.[finish]) && !stockUnavailable(barId, finish)
      ? unitPrice(bar, finish) : null;
  };
""")
    hook = '    if (!addButton.contains(cartTotal)) addButton.replaceChildren(cartLabel, cartTotal);'
    main = replace_once(main, hook, hook + """
    if (mixerBarChoice) {
      const price = mixerBarPrice();
      const withBar = mixerBarChoice.querySelector('input[value="with-bar"]');
      withBar.disabled = price === null;
      if (withBar.disabled) withBar.checked = false;
      mixerBarChoice.querySelector("[data-mixer-bar-price]").textContent =
        price === null ? "البار غير متوفر" : "+ " + money(price) + " لكل خلاط";
      const choice = selectedMixerOrder();
      addButton.disabled = !choice;
      if (!choice) {
        cartLabel.textContent = "اختَر طريقة الطلب";
        cartTotal.textContent = "";
      } else if (choice === "with-bar" && price !== null) {
        cartTotal.textContent = money(quantity * (unitPrice(product, orderColor()) + price));
      }
    }
""")
    hook = '  syncOrder();\n  window.addEventListener(holidayPriceChange, syncOrder);'
    main = replace_once(main, hook, """  mixerBarChoice?.addEventListener("change", syncOrder);
  if (id === "pop-up-basin-drain" && screen.dataset.mixerStartFinish) {
    choices.find(choice => choice.dataset.color === screen.dataset.mixerStartFinish)?.click();
  }
""" + hook)
    hook = '    const bundled = addCatalogItem(id, orderColor(), quantity);'
    return replace_once(main, hook, """
    if (mixerBarChoice) {
      const choice = selectedMixerOrder();
      if (!choice || (choice === "with-bar" && mixerBarPrice() === null)) return;
      if (choice === "with-bar") {
        addCatalogItem(mixerBarChoice.dataset.mixerBarChoice, mixerBarChoice.dataset.addonFinish, quantity);
      }
    }
""" + hook)


def optional_addon(family_key, key, finish):
    add_on = ADD_ON_KEYS.get(key)
    if add_on is None:
        return ""
    if add_on in ADD_ON_PRICES:
        slug = f"{family_key}-{add_on}"
        display_name = "بار دوش دبل" if add_on == "bar" else "شطّافة مع القاعدة والنبريش"
        static_price = ADD_ON_PRICES[add_on]
    else:
        slug, display_name, static_price = add_on, "صبّاب مغسلة POP-UP", None
    price_markup = f"${static_price}" if static_price is not None else "…"
    href = f"/{POPUP_SLUG}/{POPUP_VARIANTS[finish][0]}/" if slug == POPUP_SLUG else f"/{slug}/"
    return (f'<aside class="mixer-set-addon" data-mixer-addon="{slug}" data-addon-finish="{finish}">'
            f'<div><strong>إضافة اختيارية</strong><br><a href="{href}">{display_name}</a> '
            f'<bdi lang="en" dir="ltr">· {finish}</bdi></div>'
            '<button type="button" data-addon-add disabled>أضف للسلة · '
            f'<bdi data-addon-price dir="ltr">{price_markup}</bdi></button>'
            '<small>تُباع منفردة، وغير مشمولة بسعر الخلاط.</small>'
            '<span class="addon-status" data-addon-status role="status"></span></aside>')


ADDON_JS = """
function refreshMixerAddons() {
  for (const card of document.querySelectorAll("[data-mixer-addon]")) {
    const id = card.dataset.mixerAddon;
    const finish = card.dataset.addonFinish;
    const product = products[id];
    const valid = product && Number.isFinite(product.prices?.[finish]) && !stockUnavailable(id, finish);
    const button = card.querySelector("[data-addon-add]");
    button.disabled = !valid;
    card.querySelector("[data-addon-price]").textContent = valid ? money(unitPrice(product, finish)) : "غير متوفر";
  }
}
document.addEventListener("click", event => {
  const button = event.target.closest("[data-addon-add]");
  if (!button || button.disabled) return;
  const card = button.closest("[data-mixer-addon]");
  const id = card.dataset.mixerAddon, finish = card.dataset.addonFinish;
  if (!Number.isFinite(products[id]?.prices?.[finish]) || stockUnavailable(id, finish)) return;
  addCatalogItem(id, finish, 1);
  card.querySelector("[data-addon-status]").textContent = "انضافت الإضافة للسلة بنفس اللون.";
});
window.addEventListener(holidayPriceChange, refreshMixerAddons);
window.addEventListener("saad-private-invitation-change", refreshMixerAddons);
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", refreshMixerAddons);
else refreshMixerAddons();
"""


def install_mixer_sets(out):
    style = asset(out, "saad-mixer-sets.css", CSS.encode())
    template = (out / "basin-ch-030/index.html").read_text()
    listing_shell = (out / "clearance/index.html").read_text()
    original_catalog, = CATALOG.findall(template)
    main = (out / original_catalog.lstrip("/")).read_text()
    panel_template = get_panel(template, "basin-ch-030")
    listing_panel = get_panel(listing_shell, "clearance")
    share, records, outer_cards, family_pages, product_paths, return_paths = {}, {}, [], [], [], {}
    logo, = re.findall(r'<div class="milano-price-row">.*?</div>',
                      get_panel((out / "cobra/index.html").read_text(), "cobra-classic"), re.S)
    logo_img, = re.findall(r'<img\b[^>]*\balt="Milano Italy"[^>]*>', logo)
    logo_img = logo_img.replace('class="milano-brand"', 'class="mixer-set-brand"')
    if 'mixer-set-brand' not in logo_img:
        raise ValueError("Missing established Milano logo")

    def enhance(document, back_href):
        document = replace_once(document, '<meta charset="utf-8">',
                                f'<meta charset="utf-8">\n<link rel="stylesheet" href="{style}">')
        document = re.sub(r'<script defer src="/assets/(?:basin-list-navigation|saad-clearance-filter)-[a-f0-9]+\.js"></script>\n?', "", document)
        document = re.sub(r'(<a\b[^>]*\bid="back"[^>]*\bhref=")[^"]+"',
                          lambda m: m[1]+back_href+'"', document, count=1)
        return re.sub(r'(<meta (?:name|property)="twitter:title" content=")[^"]*"',
                      lambda m: m[1]+escape(re.search(r'<title>(.*?)</title>',document,re.S)[1],quote=True)+'"',
                      document, count=1)

    for family_order, (family_key, model, finish, finish_label, finish_ar, base_price, country, desc, prompt, pieces) in enumerate(FAMILIES):
        family_route = f"{COLLECTION}{family_key}/"
        family_name = f"طقم {model}"
        milano = family_key == "milano"
        german = country == "Germany"
        return_paths[family_key + "-set"] = COLLECTION
        family_products, cards = [], []
        photos = {}
        for key, _, _, _, count in pieces:
            if german and key in ADD_ON_IMAGE:
                photos[key] = photos[ADD_ON_IMAGE[key]]
                continue
            filenames = [f"{family_key}-{key}-{i}.webp" for i in range(1, count + 1)] if milano or german else [f"{family_key}-{key}.webp"]
            photos[key] = [asset(out, file, (MEDIA / file).read_bytes()) for file in filenames]
        cover = photos["bath"][0]
        short_finish = finish_label if german else finish_ar
        count_label = "3 قطع" if milano or german else "4 قطع"
        origin_label = f'<small class="mixer-set-origin" lang="en" dir="ltr">Made in {country}</small>'
        outer_cards.append(card(family_route, cover, family_name, (logo_img if milano else "") +
                                ((f'<small lang="en" dir="ltr">{short_finish}</small>') if german
                                 else f'<small>{short_finish} · {count_label}</small>') + origin_label))
        for i, (key, label, english, description, count) in enumerate(pieces):
            add_on_item = german and key in ADD_ON_PRICES
            price = ADD_ON_PRICES[key] if add_on_item else base_price
            slug = f"{family_key}-{key}" if add_on_item else f"{family_key}-{key}-mixer"
            path = f"/{slug}/"
            product_paths.append(path)
            return_paths[slug] = family_route
            if not add_on_item:
                family_products.append(path)
            title = ((label if key == "sprayer" else f"{label} ألماني") + f" · {finish_label}") if german else f"{label} {model}"
            photo, *rest = photos[key]
            full_desc = description
            records[slug] = {
                "name": title, "listLabel": f"{title} · {english}", "listPath": path,
                "listOrder": 68 + family_order + i/10, "search": f"{title} {english} {finish_ar} {finish} طقم خلاطات",
                "category": "mixer-sets", "price": price, "prices": {finish: price}, "defaultColor": finish,
                "images": {finish: photo}, "favoriteKey": f"saad-{slug}-favorite",
            }
            share[slug] = {"path": path, "title": f"{title} | {TEAM}", "label": "مشاركة المنتج"}
            if not add_on_item:
                cards.append(card(path, photo, label, f'<small><bdi lang="en" dir="ltr">{english}</bdi></small>', price))
            updated = replace_once(panel_template, 'id="basin-ch-030" data-basin-height-parent="/basin-mixers/short/"',
                                   f'id="{slug}" data-basin-height-parent="{family_route}"')
            updated, count = re.subn(r'<img\b[^>]*fetchpriority="high">', lambda _:
                                   f'<img width="790" height="988" src="{photo}" alt="{escape(title)} · {escape(finish_ar)}" decoding="async" fetchpriority="high">',
                                   updated, count=1)
            if count != 1:
                raise ValueError(f"Missing cover {slug}")
            gallery = "".join(
                f'<button type="button" data-gallery-color="{finish}" data-gallery-src="{src}" data-width="790" data-height="988" '
                f'aria-label="{escape(title)} · {escape(finish_ar)} · {n + 1}" aria-pressed="{str(n == 0).lower()}">'
                f'<img width="790" height="988" src="{src}" alt="" loading="lazy" decoding="async"></button>'
                for n, src in enumerate((photo, *rest))
            )
            updated = re.sub(r'(<div class="product-gallery"[^>]*>).*?(</div>)', lambda m:m[1]+gallery+m[2],
                             updated, count=1, flags=re.S)
            updated = re.sub(r'<p class="category">.*?</p>', f'<p class="category"><a href="{family_route}">{family_name}</a></p>', updated, count=1, flags=re.S)
            updated = re.sub(r'(<h1 data-screen-heading>).*?</h1>', lambda m:m[1]+escape(title)+'</h1>', updated, count=1, flags=re.S)
            updated = re.sub(r'(<p class="product-model-name"[^>]*><bdi[^>]*>).*?</bdi>', lambda m:m[1]+escape(english)+'</bdi>', updated, count=1, flags=re.S)
            updated = re.sub(r'(aria-label="إضافة )[^"]+(")', lambda m:m[1]+escape(title)+" إلى المفضّلة"+m[2], updated, count=1)
            updated = re.sub(r'<p class="price-tag">.*?</p>', lambda _: f'<p class="price-tag">${price}</p>', updated, count=1, flags=re.S)
            updated = re.sub(r'(<button class="action" data-add-cart[^>]*>).*?</button>', lambda m:
                             f'{m[1]}أضف إلى السلة · ${price}</button>', updated, count=1, flags=re.S)
            updated = re.sub(r'<p class="product-description">.*?</p>', lambda _:
                             (optional_addon(family_key, key, finish) if german and key != "bath" else "") +
                             f'<p class="product-description">{escape(full_desc)}</p>'
                             f'<p class="mixer-set-rejoin"><a href="{family_route}">شاهد بقية قطع {family_name}</a></p>'
                             f'<p class="mixer-set-warranty mixer-set-warranty--product">{escape(WARRANTY)}</p>', updated, count=1, flags=re.S)
            updated = re.sub(r'<(?:div|aside) class="warranty basin-warranty"[^>]*>.*?</(?:div|aside)>', "", updated, flags=re.S)
            finish_markup = f'<p class="mixer-set-finish-label">اللون: <bdi lang="en" dir="ltr">{escape(finish_label)}</bdi></p>'
            updated, count = re.subn(r'<div class="basin-batch-colors[^"]*">.*?</div></div>', lambda _:finish_markup, updated, count=1, flags=re.S)
            if count != 1 or 'basin-warranty' in updated:
                raise ValueError(f"Unexpected inherited product details in {slug}")
            if german and key == "bath":
                updated = replace_once(updated, '<button class="action" data-add-cart',
                                       bath_bar_choice(family_key, finish) + '<button class="action" disabled data-add-cart')
            if milano or (german and key != "sprayer"):
                updated = replace_once(updated, '<p class="price-tag">',
                                       f'<span class="velato-origin" lang="en" dir="ltr">Made in {country}</span><p class="price-tag">')
            if milano:
                updated = replace_once(updated, '<div class="qty">', logo + '<div class="qty">')
            schema = {
                "@type": "Product", "url": BASE + path, "name": title, "alternateName": english,
                "description": full_desc, "sku": slug, "color": finish_label.title(), "image": [BASE + src for src in photos[key]],
                "offers": {"@type": "Offer", "url": BASE + path, "price": price, "priceCurrency": "USD"},
            }
            if slug in OUT_OF_STOCK and OUT_OF_STOCK[slug] is None:
                schema["offers"]["availability"] = "https://schema.org/OutOfStock"
            if not (german and key == "sprayer"):
                schema["countryOfOrigin"] = {"@type": "Country", "name": country}
            if milano:
                schema["brand"] = {"@type": "Brand", "name": "Milano"}
            schemas = schema_tag(schema).replace('<script type=', '<script id="store-product-schema" type=', 1)
            schemas += breadcrumbs(((family_name,family_route),(title,path)))
            doc = personalize_head(replace_once(template, panel_template, updated), path, f"{title} | {TEAM}",
                                   full_desc, schemas, photo)
            write(out, path, enhance(doc, family_route))

        family_pages.append((family_route, f"{family_key}-set", family_name, f"{short_finish} · {count_label}", desc,
                             (logo_img if milano else "") + f'<p class="mixer-set-summary">{escape(desc)}</p>',
                             f'<p class="mixer-set-summary">{escape(prompt)}</p>'
                             '<div class="mixer-set-grid">' + "".join(cards) + '</div>',
                             ((family_name, family_route),), COLLECTION, family_products, cover))

    index_page = (COLLECTION, "mixer-sets", "أطقم خلاطات", "من علامات أخرى",
                  "أطقم خلاطات من علامات أخرى في متجر سعد. تصفّح يورو كيوب وميلانو الإيطالي والطقم الألماني بلونين.",
                  "", '<div class="mixer-set-grid mixer-set-grid--index">' + "".join(outer_cards) + '</div>',
                  (), "/collections/", [page[0] for page in family_pages], family_pages[0][-1])
    for route, slug, name, subtitle, description, heading_copy, body, crumbs, back, item_paths, cover in (index_page, *family_pages):
        panel = (f'<section class="panel" id="{slug}"><header class="mixer-set-heading">'
                 f'<h1 data-screen-heading>{name}</h1><span class="mixer-set-kicker">{subtitle}</span>'
                 + heading_copy + f'</header>{body}<p class="mixer-set-warranty">{escape(WARRANTY)}</p></section>')
        schemas = schema_tag({"@type": "CollectionPage", "url": BASE + route, "name": name, "description": description,
            "mainEntity": {"@type":"ItemList", "itemListElement": [
                {"@type":"ListItem","position":i,"url":BASE+path} for i,path in enumerate(item_paths,1)]}}) + breadcrumbs(crumbs)
        doc = personalize_head(replace_once(listing_shell, listing_panel, panel), route, f"{name} | {TEAM}", description, schemas, cover)
        # Match the section IDs used by the shared storefront router and share button.
        doc = re.sub(r'data-screen="[^"]+"', f'data-screen="{slug}"', doc, count=1)
        write(out, route, enhance(doc, back))
        share[slug] = {"path":route,"title":f"{name} | {TEAM}","label":"مشاركة المجموعة"}

    main = replace_once(main, "const products = {", "const products = {" +
                        "".join(f'\n  "{slug}": {dump(record)},' for slug, record in records.items()))
    screens = dump(["mixer-sets", *(page[1] for page in family_pages)])[1:-1]
    main = replace_once(main, 'const categoryScreens = new Set([', f'const categoryScreens = new Set([{screens}, ')
    set_routes = dump({"mixer-sets": "/collections/", **return_paths})
    main = replace_once(main, '  back.setAttribute("aria-label", parent ===',
                        f'  const mixerReturn = ({set_routes})[active];\n'
                        '  if (mixerReturn) back.href = mixerReturn;\n'
                        '  back.setAttribute("aria-label", parent ===')
    popup_variant_pages(out)
    main = install_mixer_choice_hooks(main) + "\n" + ADDON_JS
    latest = asset(out,"storefront-catalog.js",main.encode())
    share_entries = escape(dump(share)[1:-1], quote=True)
    for page in out.rglob("index.html"):
        original = page.read_text()
        if CATALOG.search(original) and original_catalog in original:
            page.write_text(original.replace(original_catalog,latest).replace('data-share-pages="{',
                                                                              'data-share-pages="{'+share_entries+',',1))
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    sitemap=out/"sitemap.xml"
    tree=ET.parse(sitemap)
    for route in [COLLECTION, *(page[0] for page in family_pages), *product_paths]:
        ET.SubElement(ET.SubElement(tree.getroot(),f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+route
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
