"""Apply storefront-wide rules after every product, edition and category has been built."""
from html import unescape
import json
from pathlib import Path
import re

from home_showcase import asset
from avatar_media import avatar_catalog_images
from cobra_plus_media import cobra_catalog_images
from cobra_classic_media import cobra_classic_catalog_images
from dinosaur_media import dinosaur_catalog_images
from pelle_media import pelle_catalog_images
from perle_media import perle_catalog_images
from origini_media import origini_catalog_images
from elevate_media import elevate_catalog_images
from sea_shell_media import sea_shell_catalog_images
from seven_media import seven_catalog_images
from dragon_media import dragon_catalog_images
from wall_piano_media import wall_piano_catalog_images
from morix_media import morix_catalog_images
from plaiting_media import plaiting_catalog_images
from ultra_l_media import ultra_l_catalog_images
from antique_mixer_media import antique_mixer_catalog_images
from six_luxury_mixer_media import luxury_six_catalog_images
from ferrari_media import ferrari_catalog_images
from like_media import like_catalog_images
from waterfall_media import waterfall_catalog_images
from java_search_pages import product_path
from image_policy import PageImages
from card_text_direction import isolate_card_text
from kitchen_rows import HANDLES, RETURN_SCRIPT, apply_rows, kitchen_rows
from stand_toilets import JACUZZI_SOURCE

SOURCE = Path(__file__).with_name('performance')
JACUZZI_DISCOUNT_CAP = 10
# The cap applies to the whole collection, not only the hydromassage models.
JACUZZI_CAP_SLUGS = frozenset(
    p["slug"] for p in json.loads((JACUZZI_SOURCE / "products.json").read_text())
)

def grohe_fixed_slugs(output):
    page = (output / "grohe/index.html").read_text()
    panel = re.search(r'<section\b[^>]*\bid="grohe"[^>]*>(.*?)</section>', page, re.S)
    if panel is None:
        raise ValueError("Missing GROHE collection for its no-discount policy")
    slugs = frozenset(re.findall(
        r'<a\b[^>]*class="[^"]*\bconcealed-accessory-card\b[^"]*"[^>]*href="/([^/?"]+)/',
        panel[1]))
    if "grohe-cistern" not in slugs:
        raise ValueError("Missing GROHE cistern for its no-discount policy")
    return slugs


def holiday_offer_script(no_discount_slugs):
    paths = json.dumps(sorted(f"/{slug}/" for slug in JACUZZI_CAP_SLUGS))
    return (f"const jacuzziDiscountCap = {JACUZZI_DISCOUNT_CAP};\n"
            f"const jacuzziDiscountPaths = new Set({paths});\n"
            f"const noDiscountPaths = new Set({json.dumps(sorted(f'/{slug}/' for slug in no_discount_slugs))});\n"
            + (SOURCE / "holiday-offer.js").read_text())
WESTERN_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٪", "01234567890123456789%")
INLINE_CODE = re.compile(r'(<(?:script|style)\b[^>]*>.*?</(?:script|style)\s*>)', re.I | re.S)
LIST_LINK = re.compile(r'<a href="([^"]*)" data-(search-product|saved)="([^"]+)" hidden>([^<]*)</a>')
MAIN = re.compile(r'<script src="(/assets/java-storefront-[a-f0-9]+-[a-f0-9]+\.js)">')
SCHEMA = re.compile(r'<script type="application/ld\+json">([^<]+)</script>')
HOME_LAYOUT = re.compile(
    r'<link rel="stylesheet" href="(/assets/(?:storefront|storefront-navigation|saad-showcase)-[a-f0-9]+\.css)"'
    r' media="print" data-store-style><noscript>(<link rel="stylesheet" href="\1">)</noscript>'
)


def once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Unexpected storefront template near {old[:90]}')
    return source.replace(old, new, 1)


def stabilize_home_layout(page, output):
    viewport = '<meta name="viewport" content="width=device-width, initial-scale=1">'
    page = once(page, viewport, '')
    page = once(page, '<meta charset="utf-8">', '<meta charset="utf-8">\n' + viewport)

    def apply_style(match):
        css = (output / match[1].lstrip('/')).read_text()
        # A sheet with dependent resources needs its original base URL.
        if re.search(r'url\s*\(|@import|</style', css, re.I):
            return match[2]
        return f'<style>{css}</style>'

    # Keep the original cascade order; the header and AURA card need their geometry at first paint.
    page, count = HOME_LAYOUT.subn(apply_style, page)
    if count != 3:
        raise ValueError(f'Expected the three homepage layout stylesheets, got {count}')
    return page


def prioritize_home_cover(output):
    target = output / 'index.html'
    page = target.read_text()
    # Inline the existing card layout at its original position in the cascade.
    collection_style, = re.finditer(r'<link rel="stylesheet" href="(/assets/store-collections-[a-f0-9]+\.css)">', page)
    css = (output / collection_style[1].lstrip('/')).read_text()
    if re.search(r'url\s*\(|@import|</style', css, re.I):
        raise ValueError('Homepage card stylesheet requires its original resource URL')
    page = once(page, collection_style[0], f'<style>{css}</style>')

    # Match the image's srcset and sizes so the browser reuses the preloaded response.
    cover, = re.findall(r'<img\b[^>]+srcset="[^"]*aura-home-cover[^"]*"[^>]*>', page)
    srcset, = re.findall(r'\bsrcset="([^"]+)"', cover)
    sizes, = re.findall(r'\bsizes="([^"]+)"', cover)
    hint = (f'<link rel="preload" as="image" fetchpriority="high" '
            f'imagesrcset="{srcset}" imagesizes="{sizes}">')
    # Place the hint after the inline opening artwork.
    insert = page.index('<link rel="stylesheet"')
    target.write_text(page[:insert] + hint + '\n' + page[insert:])


def catalog_script(source, lists, no_discount_slugs):
    search, favorites = lists
    if list(search) != list(favorites):
        raise ValueError('Search and favorite model order differs')
    index = {key: pos for pos, key in enumerate(search)}
    found = set()

    def add_fields(match):
        key = match[1]
        path, label = search[key]
        favorite_path, favorite_label = favorites[key]
        if path != favorite_path:
            raise ValueError(f'Inconsistent product path for {key}')
        legacy = re.fullmatch(r'/java-mix/(aura|nova)/#java-\1-([a-z-]+)', path)
        if legacy:
            edition, model = legacy.groups()
            path = product_path(edition, '', model)
        extras = {'listOrder': index[key], 'listPath': path}
        if key in no_discount_slugs:
            extras['maxDiscountRate'] = 0
        elif key in JACUZZI_CAP_SLUGS:
            extras['maxDiscountRate'] = JACUZZI_DISCOUNT_CAP
        name = re.match(r'\s*(?:"name"|name):\s*("(?:\\.|[^"\\])*")', match.string[match.end():match.end() + 700])
        if not name or json.loads(name[1]) != label:
            extras['listLabel'] = label
        if favorite_label != label:
            extras['favoriteLabel'] = favorite_label
        found.add(key)
        return match[0] + json.dumps(extras, ensure_ascii=False)[1:-1] + ', '

    start = source.index('const products = {')
    end = source.index('\n};', start)
    data = re.sub(r'^ {0,2}"([^"]+)": \{', add_fields, source[start:end], flags=re.M)
    if found != set(search):
        raise ValueError(f'Products missing list metadata: {set(search) - found}')
    source = source[:start] + data.translate(WESTERN_DIGITS) + source[end:]
    source = (SOURCE / 'catalog.js').read_text() + '\n' + source[source.index('function openLinkedProduct('):]
    source = once(source, 'const noMatch = document.querySelector("#no-match");\n', '')
    source = once(source, 'const cartKey =', (SOURCE / 'product-schema.js').read_text() + '\nconst cartKey =')
    source = once(source, '    const priceText = pendingPrice', '''    selectedPrices.set(id, {price: pendingPrice ? null : holidayPriceAtRate(originalUnitPrice(product, orderColor()), holidayRateForProduct(product))});
    if (!screen.hidden) renderProductSchema(screen);
    const priceText = pendingPrice''')
    source = once(source, '  selectJavaModel?.(active);', '''  if (active === 'favorites') renderCatalogFavorites();
  renderProductSchema(document.getElementById(active));
  selectJavaModel?.(active);''')
    start = source.index('query.addEventListener("input", () => {')
    end = source.index('window.addEventListener("hashchange", showScreen);', start)
    source = source[:start] + '''query.addEventListener("input", renderCatalogSearch);
window.addEventListener("storage", refreshCatalogFavorites);
window.addEventListener("pageshow", refreshCatalogFavorites);
''' + source[end:]
    source = once(source, '    image.src = products[model].images[javaFinishName(model)];', '''    image.loading = 'lazy';
    image.decoding = 'async';
    image.src = products[model].images[javaFinishName(model)];''')
    source = once(source, "    image.alt = '';", '    image.alt = choice.textContent.trim() + " · " + javaFinishName(model);')
    source = once(source, '      link.firstElementChild.src = products[model].images[javaFinishName(model)];',
                  '''      link.firstElementChild.alt = link.getAttribute('aria-label') + ' · ' + javaFinishName(model);
      link.firstElementChild.src = products[model].images[javaFinishName(model)];''')
    source = once(source, '    thumbnail.src = product.images[product.defaultColor];', '''    thumbnail.loading = "lazy";
    thumbnail.decoding = "async";
    thumbnail.src = product.images[product.defaultColor];''')
    source = once(source, 'image.src = plateImages[color];\n        }\n        image.alt = `${product.name} · ${color}`;',
                  'image.src = plateImages[color];\n        }\n        image.alt = choice.dataset.photoLabel || `${product.name} · ${color}`;')
    return once(source, '    thumbnail.alt = "";', '    thumbnail.alt = shape.models[0].ar;')


def catalog_lists(page):
    lists = {'search-product': {}, 'saved': {}}
    for path, kind, key, label in LIST_LINK.findall(page):
        lists[kind][key] = (unescape(path), unescape(label))
    return lists['search-product'], lists['saved']


def mark_product(match):
    if json.loads(match[1]).get('@type') in ('Product', 'ProductGroup'):
        return match[0].replace('<script ', '<script id="store-product-schema" ', 1)
    return match[0]


def kitchen_finish_script(main):
    main = once(main, 'const selectJavaModel = javaMixPage ? createJavaGallery() : null;\nif (javaMixPage)',
                '''const kitchenFinishModel = javaQuery.get('from') === 'kitchen'
  && /^java-(aura|nova)-(wall-)?kitchen$/.test(initialJavaModel) ? initialJavaModel : null;
const showJavaSetGallery = javaMixPage && !kitchenFinishModel;
const selectJavaModel = showJavaSetGallery ? createJavaGallery() : null;
if (showJavaSetGallery)''')
    main = once(main, "    const finishControl = document.createElement('label');",
                '''    if (id === kitchenFinishModel) {
      screen.querySelector('[aria-label="خلاطات الطقم"]')?.remove();
      for (const link of screen.querySelectorAll('[data-mixer-step]')) link.remove();
    }
    const finishControl = document.createElement('label');''')
    main = once(main, "screen.querySelector(dx < 0 ? '[data-mixer-step=\"next\"]' : '[data-mixer-step=\"previous\"]').click();",
                """if (id === kitchenFinishModel && finishPicker instanceof HTMLSelectElement) {
          const index = finishPicker.selectedIndex + (dx < 0 ? 1 : -1);
          if (index >= 0 && index < finishPicker.options.length) {
            finishPicker.selectedIndex = index;
            finishPicker.dispatchEvent(new Event('change'));
          }
        } else {
          screen.querySelector(dx < 0 ? '[data-mixer-step="next"]' : '[data-mixer-step="previous"]')?.click();
        }""")
    return once(main, '  const active = screens.some((screen) => screen.id === hash)',
                '''  const belongsToAnotherMixer = kitchenFinishModel && javaMixModelIds.has(hash) && hash !== kitchenFinishModel;
  const active = !belongsToAnotherMixer && screens.some((screen) => screen.id === hash)''')


DEFERRED_GALLERIES = {
    "/kitchen-mixers/index.html": ("kitchen", 1),
    "/decorative-vessel-basins/index.html": ("decorative-vessel-basins", 2),
    "/bathroom-fittings/index.html": ("bathroom-fittings", 2),
    "/wall-toilets/index.html": ("wall-toilets", 2),
    "/porcelain/index.html": ("porcelain", 4),
    "/bathroom-accessories/index.html": ("bathroom-accessories", 4),
    "/smart-showers/index.html": ("showers", 4),
    "/washbasins/index.html": ("washbasins", 2),
    "/grohe/index.html": ("grohe", 4),
    "/freestanding-pedestal-basins/index.html": ("freestanding-pedestal-basins", 2),
}
CARD_IMAGE = re.compile(r'<img\b[^>]*>')
IMAGE_SOURCE = re.compile(r'\bsrc="([^"]+)"')


def defer_gallery_images(page, screen, eager_count):
    section = re.compile(r'(<section\b[^>]* id="' + re.escape(screen) + r'"[^>]*)(>.*?</section>)', re.S)
    opening, content = section.search(page).groups()
    count = 0

    def defer(match):
        nonlocal count
        count += 1
        if count <= eager_count:
            return match[0]
        placeholder = IMAGE_SOURCE.sub(r'data-deferred-card-src="\1"', match[0], count=1)
        placeholder = re.sub(r' fetchpriority="[^"]+"', '', placeholder)
        return placeholder + '<noscript>' + match[0] + '</noscript>'

    content = CARD_IMAGE.sub(defer, content)
    page = section.sub(lambda _: opening + ' data-deferred-card-images' + content, page, count=1)
    return page.replace('</title>', '</title><noscript><style>'
        '[data-deferred-card-images] img[data-deferred-card-src]{display:none!important}'
        '[data-deferred-card-images] noscript{display:contents}'
        '</style></noscript>\n', 1)


def separate_storefront_text(page):
    page = page.replace('</span><small class="brand-since"', '</span> <small class="brand-since"')
    page = page.replace('>Top 10</span><small>', '>Top 10</span> <small lang="ar">')
    page = re.sub(
        r'(<a class="hero mixer-product" href="/led-mirror-[^"]+/">.*?<div class="mixer-product-copy">)(.*?)(</div></a>)',
        lambda card: re.sub(r'(<img\b[^>]*?\balt=)"[^"]*"', r'\1""', card[1], count=1)
        + card[2].replace('</strong><small', '</strong> <small')
        .replace('</small><span', '</small> <span') + card[3],
        page,
        flags=re.S,
    )
    return re.sub(
        r'(<nav class="nav"[^>]*>)(.*?)(</nav>)',
        lambda nav: nav[1] + nav[2].replace('</span>', '</span> ').replace('</a><a', '</a> <a') + nav[3],
        page,
        flags=re.S,
    )


HOLIDAY_CART_LINE = ('<div class="holiday-cart-line" id="holiday-cart-line" hidden>'
                     '<span></span><bdi dir="ltr"></bdi></div>')


def install_holiday_pricing(main, no_discount_slugs):
    original_price = '''function unitPrice(product, color) {
  return product.prices?.[color] ?? product.price;
}'''
    main = once(main, original_price, holiday_offer_script(no_discount_slugs) + "\n"
                + original_price.replace("function unitPrice", "function originalUnitPrice") + '''
function unitPrice(product, color) {
  return holidayUnitPrice(originalUnitPrice(product, color), product);
}''')
    main = once(main, '  let total = 0, count = 0;', '  let total = 0, original = 0, count = 0;')
    main = once(main, '    total += subtotal;', '''    total += subtotal;
    original += originalUnitPrice(product, item.color) * item.qty;''')
    main = once(main, '  document.querySelector("#cart-total").textContent = cart.length ? `الإجمالي: ${cartMoney(total)}` : "";', '''  const savings = holidaySavings(original, total);
  const savingLine = document.getElementById("holiday-cart-line");
  savingLine.hidden = savings <= 0;
  if (savings > 0) savingLine.querySelector("span").textContent = storefrontDiscountLabel(cart.map(item => products[itemProduct(item)]));
  savingLine.querySelector("bdi").textContent = savings > 0 ? "−" + cartMoney(savings) : "";
  const totalLabel = savings > 0 ? "الإجمالي بعد الحسم" : "الإجمالي";
  document.querySelector("#cart-total").textContent = cart.length ? `${totalLabel}: ${cartMoney(total)}` : "";''')
    main = once(main, '    if (unitPriceOutput.textContent !== priceText) unitPriceOutput.textContent = priceText;',
                '    paintHolidayUnitPrice(unitPriceOutput, priceText, pendingPrice ? null : originalUnitPrice(product, orderColor()), product);')
    main = once(main, '  syncOrder();\n  addButton.addEventListener("click",', '''  syncOrder();
  window.addEventListener(holidayPriceChange, syncOrder);
  addButton.addEventListener("click",''')
    main = once(main, 'money(product.prices[optionKey]);', 'money(unitPrice(product, optionKey));')
    main = once(main, '  for (const group of groups) group.addEventListener("change", update);',
                '  window.addEventListener(holidayPriceChange, update);\n'
                '  for (const group of groups) group.addEventListener("change", update);')
    main = once(main, '    price.textContent = money(unit);', '''    paintHolidayUnitPrice(price, money(unit), originalUnitPrice(products[model.id], color), products[model.id]);''')
    main = once(main, '  function showPhoto() {', '  window.addEventListener(holidayPriceChange, updateOrder);\n\n  function showPhoto() {')
    return main + '''
installHolidayOffer(() => {
  dismissCartNotice();
  window.dispatchEvent(new Event(holidayPriceChange));
  renderCart();
});
'''


def publish_holiday_offer(output):
    no_discount_slugs = grohe_fixed_slugs(output)
    css = asset(output, "holiday-offer.css", (SOURCE / "holiday-offer.css").read_bytes())
    standalone = ('(() => {\nconst money = value => "$" + value.toLocaleString("en-US");\n'
                  + holiday_offer_script(no_discount_slugs) + '\ninstallHolidayOffer();\n})();')
    script = asset(output, "holiday-offer.js", standalone.encode())
    for path in output.rglob("index.html"):
        page = path.read_text()
        if not re.search(r'<header class="top"[^>]*>', page):
            continue
        # These assets keep private-code prices and cart savings working.
        assets = f'<link rel="stylesheet" href="{css}">'
        if '/assets/storefront-catalog-' not in page:
            assets += f'<script defer src="{script}"></script>'
        page = page.replace('</title>', '</title>\n' + assets, 1)
        path.write_text(page)


def publish_western_digits(output):
    for path in output.rglob("*.html"):
        page = path.read_text()
        if page == page.translate(WESTERN_DIGITS):
            continue
        chunks = INLINE_CODE.split(page)
        for index, chunk in enumerate(chunks):
            if index % 2 == 0 or 'type="application/ld+json"' in chunk.partition(">")[0]:
                chunks[index] = chunk.translate(WESTERN_DIGITS)
        normalized = "".join(chunks)
        if normalized != page:
            path.write_text(normalized)



def finalize_storefront(output):
    home = (output / 'index.html').read_text()
    main_path = MAIN.search(home)[1]
    lists = catalog_lists(home)
    if not lists[0]:
        raise ValueError('Missing storefront catalog')
    no_discount_slugs = grohe_fixed_slugs(output)
    main = catalog_script((output / main_path[1:]).read_text(), lists, no_discount_slugs)
    main = once(main, 'defaultColor: "Chrome",\n    images: {"Gold": "/assets/cobra-finish-1.webp"',
                'defaultColor: "Rose gold",\n    images: {"Gold": "/assets/cobra-finish-1.webp"')
    main = cobra_catalog_images(main, output)
    main = cobra_classic_catalog_images(main, output)
    main = dinosaur_catalog_images(main, output)
    main = pelle_catalog_images(main, output)
    main = perle_catalog_images(main, output)
    main = origini_catalog_images(main, output)
    main = elevate_catalog_images(main, output)
    main = sea_shell_catalog_images(main, output)
    main = seven_catalog_images(main, output)
    main = dragon_catalog_images(main, output)
    main = wall_piano_catalog_images(main, output)
    main = morix_catalog_images(main, output)
    main = plaiting_catalog_images(main, output)
    main = ultra_l_catalog_images(main, output)
    main = antique_mixer_catalog_images(main, output)
    main = luxury_six_catalog_images(main, output)
    main = ferrari_catalog_images(main, output)
    main = like_catalog_images(main, output)
    main = waterfall_catalog_images(main, output)
    main = avatar_catalog_images(main, output)
    joyou_selection = """
  if (id === "joyou-kitchen-mixer") {
    const handles = JOYOU_HANDLES;
    const label = screen.querySelector(".product-model-name");
    const code = new URLSearchParams(location.search).get("model");
    for (const [number, handle] of Object.entries(handles)) {
      const button = choices.find(option => option.dataset.color === handle);
      button.textContent = number + " · " + button.textContent;
      button.addEventListener("click", () => { label.textContent = "JOYOU " + number; });
    }
    const selected = Object.hasOwn(handles, code) ? handles[code] : product.defaultColor;
    choices.find(option => option.dataset.color === selected).click();
  }
""".replace("JOYOU_HANDLES", json.dumps(HANDLES))
    marker = '  if (id === "cascata-oro-concealed-toilet" && requestedFinish === "chrome")'
    main = once(main, marker, joyou_selection + marker)
    main = once(main, 'if (link.hash === "#" + activeTab)', """if (link.hash === "#" + activeTab ||
        (link.pathname === "/collections/" && activeTab === "collections"))""")
    main = once(main, 'back.href = (["java-mix",', 'back.href = parent === "collections" ? "/collections/" : (["java-mix",')
    main = kitchen_finish_script(main)
    main = once(main, '    output.replaceChildren(...matches.map(card => card.cloneNode(true)));', """    output.replaceChildren(...matches.map(card => {
      if (!output.closest('[data-deferred-card-images]')) return card.cloneNode(true);
      // An inert template keeps a copied image from starting its request before insertion.
      const template = document.createElement('template');
      template.innerHTML = card.outerHTML;
      const copy = template.content.firstElementChild;
      const image = copy.querySelector('img[src]');
      if (image) {
        image.dataset.deferredCardSrc = image.getAttribute('src');
        image.removeAttribute('src');
        image.removeAttribute('fetchpriority');
      }
      return copy;
    }));""")
    main = once(main, '      syncOrder();\n      for (const button of choices) button.setAttribute',
                '      for (const button of choices) button.setAttribute')
    main = once(main, '        image.alt = choice.dataset.photoLabel || `${product.name} · ${color}`;\n      }',
                '        image.alt = choice.dataset.photoLabel || `${product.name} · ${color}`;\n      }\n      syncOrder();')
    rows = kitchen_rows(output, main)
    main = install_holiday_pricing(main, no_discount_slugs)
    return_script = asset(output, "kitchen-return.js", RETURN_SCRIPT.encode())
    replacements = {main_path: asset(output, 'storefront-catalog.js', main.encode())}
    # These are bundled scripts. Write updated, fingerprinted assets before replacing their references.
    strip, = re.findall(r'<script[^>]*src="(/assets/storefront-gallery-strip-[^"]+\.js)"', home)
    source = (output / strip[1:]).read_text()
    source = once(source, "          thumbnail.src = src;\n          thumbnail.alt = '';\n          thumbnail.loading = 'lazy';",
                  """          thumbnail.loading = 'lazy';
          thumbnail.decoding = 'async';
          thumbnail.alt = product.name + ' · ' + option.label;
          thumbnail.src = src;""")
    source = once(source, "        copy.querySelector('img').loading = 'lazy';", """        const photo = copy.querySelector('img');
        photo.removeAttribute('fetchpriority');
        photo.loading = 'lazy';""")
    source = once(source, "for (const card of rail.children)", "for (const card of rail.querySelectorAll('a[href]'))")
    source = once(source, "copy.tabIndex = -1;", "copy.tabIndex = -1;\n        copy.querySelectorAll('a').forEach(link => link.tabIndex = -1);")
    source = once(source, "    if (screen.querySelector('[data-mixer-finish]')) {", '''    if (screen.id === kitchenFinishModel) {
      const picker = screen.querySelector('.java-finish-control select');
      if (!picker) return [];
      return [...picker.options].map(option => ({
        src: product.images[option.textContent],
        label: option.textContent,
        select: () => {
          picker.value = option.value;
          picker.dispatchEvent(new Event('change'));
        },
      }));
    }

    if (screen.querySelector('[data-mixer-finish]')) {''')
    replacements[strip] = asset(output, 'storefront-gallery-strip.js', source.encode())
    share, = re.findall(r'<script[^>]*src="(/assets/java-storefront-share-[^"]+\.js)"', home)
    source = (output / share[1:]).read_text()
    source = once(source, 'if (productImage) shareImage.src = productImage.currentSrc || productImage.src;',
                  '''if (productImage) {
    shareImage.alt = productImage.alt || shareName.textContent;
    shareImage.src = productImage.currentSrc || productImage.src;
  }''')
    source = once(source, 'function currentSharePage() {', r'''function selectedProductOptions(screen, page) {
  // The JAVA MIX gallery already has its own canonical colour parameter.
  if (!screen || page?.label !== "مشاركة المنتج" || /^\/java-mix(?:[-/]|$)/.test(page.path)) return [];
  return [...screen.querySelectorAll("button[data-color][aria-pressed]")].filter(button => !button.hidden);
}

function restoreSharedProductColor() {
  const color = new URLSearchParams(location.search).get("color");
  if (!color) return;
  const screen = document.querySelector("main > section[id]:not([hidden])");
  const page = Object.hasOwn(shareOptions, screen?.id) ? shareOptions[screen.id] : null;
  const options = selectedProductOptions(screen, page);
  if (options.length < 2) return;
  const choice = options.find(button => button.dataset.color === color && !button.disabled);
  if (choice?.getAttribute("aria-pressed") !== "true") choice?.click();
}

function currentSharePage() {''')
    source = once(source, '  return { title: page.title, url: url.href, label: page.label };', '''  const options = selectedProductOptions(screen, page);
  const selected = options.find(button => button.getAttribute("aria-pressed") === "true");
  if (options.length > 1 && selected?.dataset.color) {
    url.searchParams.set("color", selected.dataset.color);
  }
  return { title: page.title, url: url.href, label: page.label };''')
    source += '''
if (document.readyState === "loading" || document.readyState === "interactive") {
  document.addEventListener("DOMContentLoaded", restoreSharedProductColor, { once: true });
} else {
  restoreSharedProductColor();
}
'''
    replacements[share] = asset(output, 'storefront-share.js', source.encode())
    navigation, = re.findall(r'<script[^>]*src="(/assets/java-storefront-navigation-[^"]+\.js)"', home)
    source = (output / navigation[1:]).read_text()
    source = once(source, '      top: card.getBoundingClientRect().top,',
                  '      top: card.getBoundingClientRect().top,\n      left: card.getBoundingClientRect().left,')
    source = once(source, '    card.focus({preventScroll: true});', """    card.focus({preventScroll: true});
    const rail = card.closest('.kitchen-marquee');
    if (rail && position?.section === section.id && position.href === card.pathname + card.search
        && Number.isFinite(position.left)) {
      rail.scrollBy({left: card.getBoundingClientRect().left - position.left, behavior: 'instant'});
    }""")
    replacements[navigation] = asset(output, 'java-storefront-navigation.js', source.encode())

    priority = asset(output, 'image-priorities.js', (SOURCE / 'image-priorities.js').read_bytes())
    images = {'/' + p.relative_to(output).as_posix() for p in (output / 'assets').rglob('*') if p.is_file()}
    logo, = [name for name in images if re.fullmatch(r'/assets/saad-copper-mark-[a-f0-9]+\.webp', name)]

    card_images = asset(output, "card-images.js", (SOURCE / "card-images.js").read_bytes())
    card_styles = asset(output, "card-images.css", (SOURCE / "card-images.css").read_bytes())

    for file in output.rglob('*.html'):
        page = file.read_text()
        if file == output / 'index.html':
            page = stabilize_home_layout(page, output)
        if MAIN.search(page):
            if catalog_lists(page) != lists:
                raise ValueError(f'Unexpected catalog links on {file}')
            page = LIST_LINK.sub('', page)
            page = once(page, '<p class="cart-total" id="cart-total">', HOLIDAY_CART_LINE + '<p class="cart-total" id="cart-total">')
            page = once(page, '<p id="no-match" hidden>ما في نتائج مطابقة.</p>', '')
            for original, updated in replacements.items():
                page = once(page, f'src="{original}"', f'src="{updated}"')
            page = once(page, f'<script src="{replacements[main_path]}">', f'<script defer src="{priority}"></script><script src="{replacements[main_path]}">')
        page = apply_rows(page, rows, return_script)
        page = SCHEMA.sub(mark_product, page)
        if '<meta http-equiv="refresh"' in page and '<h1' not in page:
            title = re.search(r'<title>([^<]+)</title>', page)[1]
            page = once(page, '<a href=', f'<h1 hidden>{title}</h1><a href=')
        route = '/' + file.relative_to(output).as_posix()
        page = re.sub(
            r'<img id="cobra-product-image"[^>]*>',
            '<img id="cobra-product-image" width="608" height="760" src="/assets/cobra-finish-3.webp" '
            'alt="خلاط مغسلة كوبرا بلس بتشطيب روز غولد">',
            page,
        )

        def cobra_selection(match):
            options = re.sub(r'(data-color="Chrome"[^>]*?aria-pressed=)"true"', r'\1"false"', match[0])
            return re.sub(r'(data-color="Rose gold"[^>]*?aria-pressed=)"false"', r'\1"true"', options)

        page = re.sub(r'<div class="options" id="color-options">.*?</div>', cobra_selection, page, count=1)
        audit = PageImages(page, route, images, logo)
        if audit.h1_count != 1:
            raise ValueError(f'Expected one H1 on {route}, got {audit.h1_count}')
        page = separate_storefront_text(isolate_card_text(audit.apply(page)))
        if route in DEFERRED_GALLERIES:
            page = defer_gallery_images(page, *DEFERRED_GALLERIES[route])
            if route in ("/porcelain/index.html", "/bathroom-accessories/index.html", "/smart-showers/index.html", "/washbasins/index.html", "/freestanding-pedestal-basins/index.html", "/grohe/index.html"):
                placeholder_css = (SOURCE / "card-images.css").read_text()
                page = page.replace('</title>', f'</title><style>{placeholder_css}</style>\n'
                                    f'<script src="{card_images}" defer></script>\n', 1)
            else:
                page = page.replace('</head>', f'<link rel="stylesheet" href="{card_styles}">\n</head>', 1)
                page += f'\n<script src="{card_images}" defer></script>\n'
        file.write_text(page)
