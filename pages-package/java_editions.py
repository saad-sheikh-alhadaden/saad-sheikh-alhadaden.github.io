"""Extend the storefront's existing JAVA MIX gallery, favorites and cart."""
from hashlib import sha256
from html import escape, unescape
import json
from pathlib import Path
import re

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
FINISH = "BLACK & ROSE GOLD"
AURA_FINISHES = {
    "polished-black-nickel": ("Polished Black Nickel", 100),
    "chrome": ("CHROME", 40),
    "black-rose-gold": (FINISH, 65),
    "chrome-rose-gold": ("CHROME & ROSE GOLD", 65),
    "gold": ("GOLD", 60),
    "rose-gold": ("ROSE GOLD", 60),
}
AURA_LANDING = "/java-mix/?edition=aura"
PRICE = AURA_FINISHES["black-rose-gold"][1]


def asset(output, name, data):
    stem, suffix = name.rsplit(".", 1)
    target = f"assets/{stem}-{sha256(data).hexdigest()[:12]}.{suffix}"
    (output / target).write_bytes(data)
    return "/" + target


def product_data(output):
    products = {}
    for _, model, arabic, english in AURA:
        images = {}
        for key, (label, _) in AURA_FINISHES.items():
            directory = SOURCE if label == FINISH else SOURCE / key
            image = (directory / f"{model}.webp").read_bytes()
            images[label] = asset(output, f"java-aura-{key}-{model}.webp", image)
        products[f"java-aura-{model}"] = {
            "name": f"JAVA MIX AURA · {english} · {arabic}",
            "search": f"java mix aura جافا ميكس أورا اورا {arabic} {english.lower()} أسود روز غولد كروم ذهبي نيكل",
            "price": PRICE,
            "defaultColor": FINISH,
            "prices": dict(AURA_FINISHES.values()),
            "images": images,
            "favoriteKey": f"saad-saved-java-aura-{model}",
            "category": "java-mix",
        }
    return products


def path_for(id):
    return f"{AURA_LANDING}#{id}"


def aura_markup(page, products):
    sections = []
    for original, model, arabic, english in AURA:
        id = f"java-aura-{model}"
        pattern = re.compile(r'<section id="java-mix-' + original + r'"[^>]*>.*?</section>', re.S)
        template = pattern.search(page)[0]
        template = re.sub(r'<section[^>]*>', f'<section id="{id}" hidden data-nosnippet>', template, count=1)
        for cube, aura, title, _ in AURA:
            template = re.sub(r'(href=")/java-mix-' + cube + r'/\?color=chrome"', lambda m: m[1] + path_for("java-aura-" + aura) + '"', template)
            template = re.sub(r'(data-mixer-choice=")java-mix-' + cube + r'("[^>]*>)[^<]*',
                              lambda m: m[1] + "java-aura-" + aura + m[2] + title, template)
        image = products[id]["images"][FINISH]
        template = re.sub(r'<img [^>]+>', f'<img src="{image}" width="790" height="988" alt="{arabic} · {escape(FINISH)}" loading="lazy" decoding="async">', template, count=1)
        template = re.sub(r'(<h2 data-screen-heading>).*?(</h2>)', rf'\g<1>{arabic}\2', template, count=1)
        template = re.sub(r'(<p class="product-model-name"[^>]*><bdi[^>]*>).*?(</bdi></p>)', rf'\g<1>{english}\2', template, count=1)
        template = template.replace('JAVA MIX · <bdi data-mixer-finish>CHROME', 'JAVA MIX AURA · <bdi data-mixer-finish>' + escape(FINISH))
        template = re.sub(r'\$\d+', f'${PRICE}', template)
        sections.append(template)
    return "".join(sections)


def aura_colors(covers):
    cards = []
    for key, (label, price) in AURA_FINISHES.items():
        cards.append(
            f'<a class="hero mixer-product java-finish-card" href="{AURA_LANDING}&amp;color={key}">'
            f'<img src="{covers[key]}" alt="" width="790" height="988" loading="lazy" decoding="async">'
            f'<div class="aura-finish-copy" dir="ltr"><strong>{escape(label)}</strong>'
            f'<span>PRICE: ${price}</span></div></a>'
        )
    return ('<section class="panel" id="java-mix-aura-edition" data-nosnippet hidden>'
            '<h2 data-screen-heading>أورا <bdi dir="ltr">AURA</bdi></h2>'
            '<div class="java-finish-list" aria-label="ألوان أورا">' + "".join(cards) + '</div></section>')


def add_editions(page, products, covers, edition_cover, include_aura):
    editions = f'''<nav class="java-editions" aria-label="إصدارات جافا ميكس">
<a class="java-edition" href="/java-mix/?edition=aura"><img src="{edition_cover}" alt="" width="790" height="988" loading="lazy"><strong dir="ltr">AURA</strong></a>
<a class="java-edition" href="/java-mix/?edition=cube"><img src="/assets/java-mix-set-chrome.webp" alt="" width="790" height="988" loading="lazy"><strong dir="ltr">CUBE</strong></a>
<div class="java-edition-soon" lang="en" dir="ltr" aria-label="Coming soon">S O O N</div>
</nav>
<div class="java-brand-note">
  <h2><bdi lang="en" dir="ltr">JAVA MIX</bdi></h2>
  <p>العلامة التجارية الخاصة بشركة <bdi lang="en" dir="ltr">SAAD</bdi>.</p>
  <p>أطقم خلاطات مصنوعة من النحاس، بخطوط مدروسة وتشطيبات تبرز تفاصيل كل قطعة. من انحناءات <bdi lang="en" dir="ltr">AURA</bdi> إلى الخطوط الهندسية لـ<bdi lang="en" dir="ltr">CUBE</bdi>، لكل تشكيلة طابعها الخاص.</p>
</div>'''
    def replace(match):
        cube = re.sub(r'<section[^>]+>', '<section class="panel" id="java-mix-cube-edition" data-nosnippet hidden>', match[0], count=1)
        cube = re.sub(r'<h[12][^>]*>.*?</h[12]>', '<h2 data-screen-heading>كيوب <bdi dir="ltr">CUBE</bdi></h2>', cube, count=1)
        cube = cube.replace('href="/java-mix/?color=', 'href="/java-mix/?edition=cube&amp;color=')
        opening = re.match(r'<section[^>]+>', match[0])[0]
        heading = re.search(r'<(h[12]) data-screen-heading>.*?</\1>', match[0], re.S)
        tag = heading[1]
        title = (f'<{tag} class="java-edition-heading" data-screen-heading>'
                 f'<span>أطقم خلاطات</span> <bdi lang="en" dir="ltr">JAVA MIX</bdi></{tag}>')
        aura = aura_colors(covers) + aura_markup(page, products) if include_aura else ""
        return opening + title + editions + "</section>" + cube + aura
    return COLLECTION.sub(replace, page, count=1)


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Storefront script changed near {old[:110]}")
    return text.replace(old, new, 1)


def mixer_script(js, products):
    js = replace_once(js, 'const products = {', 'const products = {\n' +
                      ''.join(f'  "{id}": {json.dumps(product, ensure_ascii=False)},\n' for id, product in products.items()))
    js = js.replace('  target.search = location.search;', '  if (!target.search) target.search = location.search;', 1)
    start = js.index('const requestedFinish = ')
    end = js.index('const selectJavaModel = ', start)
    js = js[:start] + '''const javaQuery = new URLSearchParams(location.search);
const requestedFinish = javaQuery.get("color");
const javaEdition = javaQuery.get("edition");
const auraEdition = javaEdition === "aura" && document.documentElement.dataset.screen === "java-mix";
const auraIds = ''' + json.dumps(list(products)) + ''';
const auraFinishes = ''' + json.dumps({key: value[0] for key, value in AURA_FINISHES.items()}) + ''';
const editionFinishes = auraEdition ? auraFinishes : javaMixFinishes;
const validFinish = Object.hasOwn(editionFinishes, requestedFinish);
const defaultJavaFinish = auraEdition ? "black-rose-gold" : "chrome";
let javaMixFinish = validFinish ? requestedFinish : defaultJavaFinish;
const javaMixModelIds = new Set(auraEdition ? auraIds :
  ["java-mix-mini-basin-mixer", "java-mix-shower-mixer", "java-mix-toilet-mixer", "java-mix-tall-mixer", "java-mix-wall-kitchen-mixer"]);
const firstJavaMixModel = [...javaMixModelIds][0];
const javaFinishGallery = document.documentElement.dataset.screen === "java-mix"
  && (validFinish || (auraEdition && auraIds.includes(location.hash.slice(1))));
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
                      "  const editionName = auraEdition ? 'AURA' : 'CUBE';\n"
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
                      '  const initialScreen = baseScreen === "java-mix" && ["cube", "aura"].includes(javaEdition) ? "java-mix-" + javaEdition + "-edition" : baseScreen;')
    js = replace_once(js, 'const categoryScreens = new Set([', 'const categoryScreens = new Set(["java-mix-cube-edition", "java-mix-aura-edition", ')
    js = replace_once(js, '  back.setAttribute("aria-label", parent ===',
                      '  if (active === "java-mix-cube-edition" || active === "java-mix-aura-edition") back.href = "/java-mix/";\n  back.setAttribute("aria-label", parent ===')
    return js


def update_java_editions(output):
    products = product_data(output)
    edition_cover = asset(output, "java-aura-edition-cover.webp", (SOURCE / "edition-cover.webp").read_bytes())
    covers = {key: asset(output, f"java-aura-set-{key}.webp", (SOURCE / key / "cover.webp").read_bytes())
              for key in AURA_FINISHES}
    css = asset(output, "java-editions.css", (SOURCE / "edition.css").read_bytes())
    scripts = {}
    for script in (output / "assets").glob("storefront-*.js"):
        content = script.read_text()
        if 'const javaMixFinishes = ' in content:
            updated = mixer_script(content, products)
        elif 'الرجوع لألوان جافا مكس' in content:
            updated = content.replace('returnLink.href = "/java-mix/";', 'returnLink.href = auraEdition ? "/java-mix/?edition=aura" : "/java-mix/?edition=cube";', 1)
        elif 'function currentSharePage()' in content:
            updated = content.replace('  if (page.path.startsWith("/java-mix-")', '''  if (current?.startsWith("java-aura-") && Object.hasOwn(auraFinishes, color)) {
    url.searchParams.set("color", color);
  }
  if (page.path.startsWith("/java-mix-")''', 1)
        else:
            continue
        scripts["/assets/" + script.name] = asset(output, "java-" + script.name, updated.encode())

    for path in output.rglob("index.html"):
        page = path.read_text()
        if not COLLECTION.search(page):
            continue
        is_java = path == output / "java-mix" / "index.html"
        page = add_editions(page, products, covers, edition_cover, is_java)
        page = page.replace('<div class="app">', f'<link rel="stylesheet" href="{css}"><div class="app">', 1)
        for original, updated in scripts.items():
            page = page.replace(f'src="{original}"', f'src="{updated}"')
        for attribute in ("data-saved", "data-search-product"):
            pattern = re.compile(r'<a [^<>]* ' + attribute + r'="java-mix-mini-basin-mixer"[^<>]*>[^<]*</a>')
            links = "".join(f'<a href="{path_for(id)}" {attribute}="{id}" hidden>{arabic} · AURA</a>'
                            for id, (_, _, arabic, _) in zip(products, AURA))
            page = pattern.sub(lambda m: m[0] + links, page, count=1)
        def share(match):
            existing = json.loads(unescape(match[1]))
            for id, (_, _, arabic, _) in zip(products, AURA):
                existing[id] = {"path": path_for(id), "title": f"{arabic} | JAVA MIX AURA", "label": "مشاركة الموديل"}
            existing["java-mix-cube-edition"] = {"path": "/java-mix/?edition=cube", "title": "JAVA MIX CUBE", "label": "مشاركة المجموعة"}
            existing["java-mix-aura-edition"] = {"path": AURA_LANDING, "title": "JAVA MIX AURA", "label": "مشاركة المجموعة"}
            return 'data-share-pages="' + escape(json.dumps(existing, ensure_ascii=False), quote=True) + '"'
        page = SHARE.sub(share, page, count=1)
        path.write_text(page)

    return edition_cover
