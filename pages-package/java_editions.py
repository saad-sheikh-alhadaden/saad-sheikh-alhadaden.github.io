"""Extend the storefront's existing JAVA MIX gallery, favorites and cart."""
from hashlib import sha256
from html import escape, unescape
import json
from pathlib import Path
import re

from java_product_copy import DESCRIPTIONS, FINISH_NAMES, describe_panels, item_type

SOURCE = Path(__file__).with_name("java-aura")
AURA = (
    ("mini-basin-mixer", "basin", "خلاط مغسلة أورا", "Aura Basin Mixer"),
    ("shower-mixer", "bath", "خلاط بانيو أورا", "Aura Bath Mixer"),
    ("toilet-mixer", "toilet", "خلاط تواليت أورا", "Aura Toilet Mixer"),
    ("tall-mixer", "kitchen", "خلاط مجلى أورا", "Aura Kitchen Mixer"),
    ("wall-kitchen-mixer", "wall-kitchen", "خلاط مجلى جداري أورا", "Aura Wall-Mounted Kitchen Mixer"),
)
COLLECTION = re.compile(r'<section class="panel" id="java-mix"[^>]*>.*?</section>', re.S)
SHARE = re.compile(r'data-share-pages="([^"]*)"')
AURA_FINISHES = {
    "polished-black-nickel": ("Polished Black Nickel", 100),
    "chrome": ("CHROME", 40),
    "black-rose-gold": ("BLACK & ROSE GOLD", 65),
    "chrome-rose-gold": ("CHROME & ROSE GOLD", 65),
    "gold": ("GOLD", 60),
    "rose-gold": ("ROSE GOLD", 60),
}
NOVA_FINISHES = {
    "chrome": ("CHROME", 33),
    "rose-gold": ("ROSE GOLD", 43),
    "gold": ("GOLD", 43),
    "polished-black-nickel": ("Polished Black Nickel", 50),
}
EDITIONS = {
    "aura": ("أورا", AURA_FINISHES, "black-rose-gold"),
    "nova": ("نوفا", NOVA_FINISHES, "chrome"),
}


def edition_url(edition):
    return f"/java-mix/{edition}/"


def edition_models(edition):
    if edition == "aura":
        return AURA
    return tuple((original, model, arabic.replace("أورا", "نوفا"), english.replace("Aura", "Nova"))
                 for original, model, arabic, english in AURA)


def asset(output, name, data):
    stem, suffix = name.rsplit(".", 1)
    target = f"assets/{stem}-{sha256(data).hexdigest()[:12]}.{suffix}"
    (output / target).write_bytes(data)
    return "/" + target


def product_id(edition, model):
    return f"java-{edition}-{model}"


def product_data(output, edition):
    title, finishes, default = EDITIONS[edition]
    default_label, default_price = finishes[default]
    source = SOURCE.with_name(f"java-{edition}")
    products = {}
    for _, model, arabic, english in edition_models(edition):
        images = {}
        for key, (label, _) in finishes.items():
            directory = source if edition == "aura" and key == default else source / key
            image = (directory / f"{model}.webp").read_bytes()
            images[label] = asset(output, f"java-{edition}-{key}-{model}.webp", image)
        id = product_id(edition, model)
        products[id] = {
            "name": f"JAVA MIX {edition.upper()} · {english} · {arabic}",
            "search": f"java mix {edition} جافا ميكس {title} {arabic} {english.lower()} {item_type(edition, model)} {DESCRIPTIONS[edition][model]} {' '.join(FINISH_NAMES[name] for name, _ in finishes.values())}",
            "price": default_price,
            "defaultColor": default_label,
            "prices": dict(finishes.values()),
            "images": images,
            "favoriteKey": f"saad-saved-{id}",
            "category": "java-mix",
        }
    return products


def path_for(edition, model):
    return f"{edition_url(edition)}#{product_id(edition, model)}"


def edition_markup(page, edition, products):
    models = edition_models(edition)
    sections = []
    for original, model, arabic, english in models:
        id = product_id(edition, model)
        pattern = re.compile(r'<section id="java-mix-' + original + r'"[^>]*>.*?</section>', re.S)
        template = pattern.search(page)[0]
        template = re.sub(r'<section[^>]*>', f'<section id="{id}" hidden data-nosnippet>', template, count=1)
        for cube, slug, title, _ in models:
            template = re.sub(r'(href=")/java-mix-' + cube + r'/\?color=chrome"', lambda m: m[1] + path_for(edition, slug) + '"', template)
            template = re.sub(r'(data-mixer-choice=")java-mix-' + cube + r'("[^>]*>)[^<]*',
                              lambda m: m[1] + product_id(edition, slug) + m[2] + title, template)
        product = products[id]
        finish = escape(product["defaultColor"])
        image = product["images"][product["defaultColor"]]
        template = re.sub(r'<img [^>]+>', f'<img src="{image}" width="790" height="988" alt="{arabic} · {finish}" loading="lazy" decoding="async">', template, count=1)
        template = re.sub(r'(<h2 data-screen-heading>).*?(</h2>)', lambda m: m[1] + arabic + m[2], template, count=1)
        template = re.sub(r'(<p class="product-model-name"[^>]*><bdi[^>]*>).*?(</bdi></p>)', lambda m: m[1] + english + m[2], template, count=1)
        template = template.replace('JAVA MIX · <bdi data-mixer-finish>CHROME', f'JAVA MIX {edition.upper()} · <bdi data-mixer-finish>{finish}')
        template = re.sub(r'\$\d+', f'${product["price"]}', template)
        sections.append(template)
    return "".join(sections)


def edition_colors(edition, covers):
    title, finishes, _ = EDITIONS[edition]
    cards = []
    for key, (label, price) in finishes.items():
        cards.append(
            f'<a class="hero mixer-product java-finish-card" href="{edition_url(edition)}?color={key}">'
            f'<img src="{covers[key]}" alt="تشكيلة {title} بتشطيب {escape(label)}" width="790" height="988" loading="lazy" decoding="async">'
            f'<div class="aura-finish-copy" dir="ltr"><strong>{escape(label)}</strong>'
            f'<span>PRICE: ${price}</span></div></a>'
        )
    return (f'<section class="panel" id="java-mix-{edition}-edition" data-nosnippet hidden>'
            f'<h2 data-screen-heading>{title} <bdi dir="ltr">{edition.upper()}</bdi></h2>'
            f'<div class="java-finish-list" aria-label="ألوان {title}">' + "".join(cards) + '</div></section>')


def add_editions(page, products, covers, card_covers, include_products):
    cards = "\n".join(
        f'<a class="java-edition" href="{edition_url(edition)}">'
        f'<img src="{cover}" alt="خلاطات جافا ميكس {edition.upper()}" width="790" height="988" loading="lazy">'
        f'<strong dir="ltr">{edition.upper()}</strong></a>'
        for edition, cover in card_covers.items()
    )
    editions = f'''<nav class="java-editions" aria-label="إصدارات جافا ميكس">
{cards}
</nav>
<div class="java-brand-note">
  <h2><bdi lang="en" dir="ltr">JAVA MIX</bdi></h2>
  <p>جافا ميكس، العلامة التجارية الخاصة بشركة <bdi lang="en" dir="ltr">SAAD</bdi>.</p>
  <p>أطقم خلاطات مصنوعة من النحاس، بخطوط مدروسة وتشطيبات تبرز تفاصيل كل قطعة. لكل تشكيلة طابعها الخاص، من القوس الانسيابي في <bdi lang="en" dir="ltr">AURA</bdi>، إلى الخطوط الهندسية في <bdi lang="en" dir="ltr">CUBE</bdi>، وصولاً إلى الانحناءات الناعمة في <bdi lang="en" dir="ltr">NOVA</bdi>.</p>
</div>'''
    def replace(match):
        cube = re.sub(r'<section[^>]+>', '<section class="panel" id="java-mix-cube-edition" data-nosnippet hidden>', match[0], count=1)
        cube = re.sub(r'<h[12][^>]*>.*?</h[12]>', '<h2 data-screen-heading>كيوب <bdi dir="ltr">CUBE</bdi></h2>', cube, count=1)
        cube = cube.replace('href="/java-mix/?color=', 'href="/java-mix/cube/?color=')
        opening = re.match(r'<section[^>]+>', match[0])[0]
        heading = re.search(r'<(h[12]) data-screen-heading>.*?</\1>', match[0], re.S)
        tag = heading[1]
        title = (f'<{tag} class="java-edition-heading" data-screen-heading>'
                 f'<span>أطقم خلاطات</span> <bdi lang="en" dir="ltr">JAVA MIX</bdi></{tag}>')
        galleries = "".join(edition_colors(edition, covers[edition]) + edition_markup(page, edition, products)
                            for edition in EDITIONS) if include_products else ""
        return opening + title + editions + "</section>" + cube + galleries
    return COLLECTION.sub(replace, page, count=1)


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Storefront script changed near {old[:110]}")
    return text.replace(old, new, 1)


def mixer_script(js, products):
    js = replace_once(js, 'const products = {', 'const products = {\n' +
                      ''.join(f'  "{id}": {json.dumps(product, ensure_ascii=False)},\n' for id, product in products.items()))
    js = replace_once(js, 'const javaMixFinishes = ', 'const javaFinishArabic = ' +
                      json.dumps(FINISH_NAMES, ensure_ascii=False) + ';\nconst javaMixFinishes = ')
    for original, model, _, _ in AURA:
        # Keep the existing in-store search terms and add the verified Arabic type.
        pattern = r'("java-mix-' + original + r'": \{"name": "[^"]*", "search": ")'
        js = re.sub(pattern, lambda m: m[1] + item_type("cube", model) + " " + DESCRIPTIONS["cube"][model] + " ", js, count=1)
    js = js.replace('  target.search = location.search;', '  if (!target.search) target.search = location.search;', 1)
    start = js.index('const requestedFinish = ')
    end = js.index('const selectJavaModel = ', start)
    js = js[:start] + '''const initialJavaTitle = document.title;
const javaProductTitle = heading => heading.textContent.trim() + " | جافا ميكس JAVA MIX – SAAD";
const javaQuery = new URLSearchParams(location.search);
const requestedFinish = javaQuery.get("color");
const javaEdition = document.documentElement.dataset.javaEdition || javaQuery.get("edition");
if (location.pathname === "/java-mix/" && ["aura", "cube", "nova"].includes(javaEdition)) {
  const canonical = new URL(location.href);
  canonical.pathname = "/java-mix/" + javaEdition + "/";
  canonical.searchParams.delete("edition");
  location.replace(canonical.href);
}
const javaEditions = ''' + json.dumps({
    edition: {
        "ids": [product_id(edition, model) for _, model, _, _ in edition_models(edition)],
        "finishes": {key: value[0] for key, value in finishes.items()},
        "defaultFinish": default,
    }
    for edition, (_, finishes, default) in EDITIONS.items()
}) + ''';
const onJavaCollection = document.documentElement.dataset.screen === "java-mix";
const currentEdition = onJavaCollection && Object.hasOwn(javaEditions, javaEdition) ? javaEditions[javaEdition] : null;
const editionFinishes = currentEdition?.finishes ?? javaMixFinishes;
const validFinish = Object.hasOwn(editionFinishes, requestedFinish);
const defaultJavaFinish = currentEdition?.defaultFinish ?? "chrome";
let javaMixFinish = validFinish ? requestedFinish : defaultJavaFinish;
const javaMixModelIds = new Set(currentEdition?.ids ??
  ["java-mix-mini-basin-mixer", "java-mix-shower-mixer", "java-mix-toilet-mixer", "java-mix-tall-mixer", "java-mix-wall-kitchen-mixer"]);
const initialJavaModel = document.documentElement.dataset.javaModel;
const firstJavaMixModel = initialJavaModel || [...javaMixModelIds][0];
const javaFinishGallery = onJavaCollection
  && (initialJavaModel || validFinish || (currentEdition && javaMixModelIds.has(location.hash.slice(1))));
const javaMixPage = javaFinishGallery || javaMixModelIds.has(document.documentElement.dataset.screen);
if (javaMixPage) window.addEventListener("popstate", () => {
  const key = new URLSearchParams(location.search).get("color");
  const next = Object.hasOwn(editionFinishes, key) ? key : defaultJavaFinish;
  if (next === javaMixFinish) return;
  javaMixFinish = next;
  document.dispatchEvent(new Event("java-finish-change"));
});
const javaFinishName = model => {
  const product = products[model];
  const finish = editionFinishes[javaMixFinish];
  return Object.hasOwn(product.images, finish) ? finish : product.defaultColor;
};

''' + js[end:]
    js = replace_once(js, 'const selectJavaModel = javaFinishGallery ? createJavaGallery() : null;\nif (javaFinishGallery)',
                      'const selectJavaModel = javaMixPage ? createJavaGallery() : null;\nif (javaMixPage)')
    js = replace_once(js, "  const footer = document.querySelector('.app > .nav');\n  const selector", "  const selector")
    js = replace_once(js, "  const grip = document.createElement('button');\n  grip.type = 'button';\n  grip.className = 'java-gallery-grip';",
                      "  const finishTitle = document.createElement('div');\n  finishTitle.className = 'java-gallery-finish-title';")
    js = replace_once(js, "  grip.dir = 'ltr';", "  finishTitle.dir = 'ltr';")
    js = replace_once(js, "  grip.textContent = 'JAVA MIX · ' + javaMixFinishes[javaMixFinish];",
                      "  const editionName = currentEdition ? javaEdition.toUpperCase() : 'CUBE';\n"
                      "  finishTitle.textContent = editionName + ' · ' + javaFinishName(firstJavaMixModel);")
    js = replace_once(js, 'products[model].images[javaMixFinishes[javaMixFinish]]', 'products[model].images[javaFinishName(model)]')
    js = replace_once(js, '  selector.append(grip, thumbnails);', '''  document.addEventListener('java-finish-change', () => {
    finishTitle.textContent = editionName + ' · ' + javaFinishName(firstJavaMixModel);
    for (const link of thumbnails.children) {
      const model = link.hash.slice(1);
      const url = new URL(location.href);
      url.hash = model;
      link.href = url.href;
      link.firstElementChild.src = products[model].images[javaFinishName(model)];
    }
  });
  selector.append(finishTitle, thumbnails);''')
    start = js.index("  let offset = 0;", js.index("function createJavaGallery()"))
    end = js.index("  return function selectModel(id)", start)
    js = js[:start] + '''  function measure() {
    selector.style.setProperty('--rail-header', header.offsetHeight + 'px');
  }
  new ResizeObserver(measure).observe(header);

''' + js[end:]
    start = js.index("    color = javaMixFinishes[javaMixFinish];")
    end = js.index('    for (const choice of screen.querySelectorAll("[data-mixer-choice]"))', start)
    js = js[:start] + (SOURCE / "picker.js").read_text() + js[end:]
    js = replace_once(js, '  const initialScreen = baseScreen === "java-mix" && Object.hasOwn(javaMixFinishes, requestedFinish)\n    ? "java-mix-" + requestedFinish : baseScreen;',
                      '  const initialScreen = baseScreen === "java-mix" && (javaEdition === "cube" || currentEdition) ? "java-mix-" + javaEdition + "-edition" : baseScreen;')
    js = replace_once(js, 'const categoryScreens = new Set([', 'const categoryScreens = new Set(["java-mix-cube-edition", "java-mix-aura-edition", "java-mix-nova-edition", ')
    js = replace_once(js, '  back.setAttribute("aria-label", parent ===',
                      '  if (active === "java-mix-cube-edition" || active === "java-mix-aura-edition" || active === "java-mix-nova-edition") back.href = "/java-mix/";\n  back.setAttribute("aria-label", parent ===')
    js = replace_once(js, '  selectJavaModel?.(active);', """  selectJavaModel?.(active);
  const titleHeading = document.getElementById(active)?.querySelector('[data-java-finish-ar]')?.closest('[data-screen-heading]');
  if (titleHeading) document.title = javaProductTitle(titleHeading);
  else if (javaMixPage && document.title !== initialJavaTitle) document.title = initialJavaTitle;""")
    return js


def update_java_editions(output):
    products = {id: product for edition in EDITIONS for id, product in product_data(output, edition).items()}
    edition_cover = asset(output, "java-aura-edition-cover.webp", (SOURCE / "edition-cover.webp").read_bytes())
    card_covers = {}
    for edition in ("aura", "cube", "nova"):
        name = f"java-{edition}-card-cover.webp"
        card_covers[edition] = asset(output, name, SOURCE.with_name(name).read_bytes())
    covers = {
        edition: {
            key: asset(output, f"java-{edition}-set-{key}.webp",
                       (SOURCE.with_name(f"java-{edition}") / key / "cover.webp").read_bytes())
            for key in finishes
        }
        for edition, (_, finishes, _) in EDITIONS.items()
    }
    css = asset(output, "java-editions.css", (SOURCE / "edition.css").read_bytes())
    scripts = {}
    for script in (output / "assets").glob("storefront-*.js"):
        content = script.read_text()
        if 'const javaMixFinishes = ' in content:
            updated = mixer_script(content, products)
        elif 'الرجوع لألوان جافا مكس' in content:
            updated = content.replace('returnLink.href = "/java-mix/";', 'returnLink.href = "/java-mix/" + (currentEdition ? javaEdition : "cube") + "/";', 1)
        elif 'function currentSharePage()' in content:
            updated = content.replace('  if (page.path.startsWith("/java-mix-")', '''  if (currentEdition?.ids.includes(current) && Object.hasOwn(editionFinishes, color)) {
    url.searchParams.set("color", color);
  }
  if (page.path.startsWith("/java-mix-")''', 1)
        else:
            continue
        scripts["/assets/" + script.name] = asset(output, "java-" + script.name, updated.encode())

    items = {f"java-mix-{original}": ("cube", model, "CHROME") for original, model, _, _ in AURA}
    for edition, (_, finishes, default) in EDITIONS.items():
        for _, model, _, _ in AURA:
            items[product_id(edition, model)] = (edition, model, finishes[default][0])

    for path in output.rglob("index.html"):
        page = path.read_text()
        if not COLLECTION.search(page):
            continue
        is_java = path == output / "java-mix" / "index.html"
        page = describe_panels(add_editions(page, products, covers, card_covers, is_java), items)
        page = page.replace('<div class="app">', f'<link rel="stylesheet" href="{css}"><div class="app">', 1)
        for original, updated in scripts.items():
            page = page.replace(f'src="{original}"', f'src="{updated}"')
        for attribute in ("data-saved", "data-search-product"):
            pattern = re.compile(r'<a [^<>]* ' + attribute + r'="java-mix-mini-basin-mixer"[^<>]*>[^<]*</a>')
            links = "".join(
                f'<a href="{path_for(edition, model)}" {attribute}="{product_id(edition, model)}" hidden>{arabic} · {edition.upper()}</a>'
                for edition in EDITIONS for _, model, arabic, _ in edition_models(edition)
            )
            page = pattern.sub(lambda m: m[0] + links, page, count=1)
        def share(match):
            existing = json.loads(unescape(match[1]))
            for edition in EDITIONS:
                for _, model, arabic, _ in edition_models(edition):
                    existing[product_id(edition, model)] = {
                        "path": path_for(edition, model), "title": f"{arabic} | JAVA MIX {edition.upper()}", "label": "مشاركة الموديل",
                    }
            for edition in ("cube", *EDITIONS):
                existing[f"java-mix-{edition}-edition"] = {
                    "path": edition_url(edition), "title": f"JAVA MIX {edition.upper()}", "label": "مشاركة المجموعة",
                }
            return 'data-share-pages="' + escape(json.dumps(existing, ensure_ascii=False), quote=True) + '"'
        page = SHARE.sub(share, page, count=1)
        path.write_text(page)

    return edition_cover, card_covers, products
