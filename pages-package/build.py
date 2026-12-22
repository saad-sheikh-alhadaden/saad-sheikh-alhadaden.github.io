"""Verify storefront source files and build the Cloudflare Pages output."""

from hashlib import sha256
from io import BytesIO
import json
import re
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from android_download import publish_android_download
from antique_collection import publish_antique_collection
from catalog_lastmod import install_catalog_lastmod
from branches_page import optimize_branches
from cube_product_page import slim_cube_product_page
from catalog_search import install_catalog_search
from catalogue_home import install_catalogue
from avatar_media import install_avatar_album
from cobra_plus_media import install_cobra_plus_album
from cobra_classic_media import install_cobra_classic_album
from dinosaur_media import install_dinosaur_album
from pelle_media import install_pelle_album
from perle_media import install_perle_album
from origini_media import install_origini_album
from elevate_media import install_elevate_photos
from sea_shell_media import install_sea_shell_photos
from seven_media import install_seven_photos
from dragon_media import install_dragon_photos
from wall_piano_media import install_wall_piano_photos
from morix_media import install_morix_photos
from plaiting_media import install_plaiting_photos
from ultra_l_media import install_ultra_l_photos
from antique_mixer_media import install_antique_mixer_photos
from anello_media import install_anello_photos
from slim_media import install_slim_photos
from love_media import install_love_photos
from like_media import install_like_album
from waterfall_media import install_waterfall_album
from category_pages import build_category_pages
from collections_page import publish_collections
from discover_home import install_discover_home
from bath_deck import install_bath_deck
from currency import install_currency
from image_filenames import publish_image_filenames, publish_versioned_photos
from image_search_details import improve_image_search
from stock_availability import publish_stock_availability
from home_showcase import asset, install_showcase
from home_previews import publish_home_previews
from private_invitation import publish_private_invitation
from heritage_page import install_heritage_page
from home_clearance import install_home_clearance
from clearance_store import install_clearance
from mixer_sets import install_mixer_sets
from shattaf_listing import install_shattaf_listing
from six_luxury_mixer_media import install_luxury_six_photos
from store_back import install_store_back, expose_store_back
from store_policy import publish_store_policy
from saad_reviews import install_reviews
from saad_image_sitemap import complete_image_sitemap
from java_editions import update_java_editions
from java_search_pages import install_java_search_pages
from milano import align_milano_branding
from meccanica_product import install_meccanica, install_solaris
from goccia_products import install_goccia
from basin_batch import install_basin_batch
from basin_polish import polish_basin
from kitchen_new_products import install_kitchen_new_products
from tall_cobra import install_tall_cobra
from curva_product import install_curva
from piano_sink import install_kitchen_sinks
from search_metadata import install_search_metadata
from optimize import optimize_pages
from stand_toilets import add_stand_toilets
from store_collections import install_collections
from saad_social_icons import correct_whatsapp_icons
from storefront_performance import finalize_storefront, prioritize_home_cover, publish_holiday_offer, publish_western_digits

package = Path(__file__).resolve().parent
repo = package.parent
output = repo / "dist"
manifest = json.loads((package / "manifest.json").read_text(encoding="utf-8"))
archive_data = b"".join(part.read_bytes() for part in sorted(package.glob("part-*")))

with ZipFile(BytesIO(archive_data)) as archive:
    for target, (expected, original) in manifest.items():
        content = (repo / original).read_bytes() if original else archive.read(target)
        if sha256(content).hexdigest() != expected:
            raise ValueError(f"Unexpected file contents: {target}")
        if target == "index.html":
            charset = b'<meta charset="utf-8">\n'
            verification = (
                b'<meta name="google-site-verification" '
                b'content="7H2pFR3kpQIW2QJj-Eic9pC4HMB8ZkY5-nV9VYSVG2w">\n'
            )
            body_start = b'<div class="app">\n'
            if content.count(charset) != 1 or content.count(body_start) != 1:
                raise ValueError("The homepage layout changed.")
            content = content.replace(charset, b"<head>\n" + charset + verification, 1)
            content = content.replace(body_start, b"</head>\n<body>\n" + body_start, 1)
            content += b"</body>\n</html>\n"
        path = output / target
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

optimize_pages(output)
add_stand_toilets(output)
build_category_pages(output)
install_currency(output)
align_milano_branding(output)
for name in ("404.html", "_headers", "_redirects"):
    copyfile(package / name, output / name)

aura_cover, java_covers, java_products = update_java_editions(output)
install_showcase(output, aura_cover)
install_collections(output)
install_java_search_pages(output, java_covers, java_products)

analytics = asset(output, "store-analytics.js", (package / "store-analytics.js").read_bytes())
tag = f'<script defer src="{analytics}" data-measurement-id="G-D7697DTJDB"></script>'
for page in output.rglob("index.html"):
    if page.relative_to(output).parts[0] in {"admin", "order-invoice"}:
        continue
    html = page.read_text()
    charset = '<meta charset="utf-8">'
    if charset not in html:
        raise ValueError(f"Missing charset for storefront analytics: {page.relative_to(output)}")
    page.write_text(html.replace(charset, charset + "\n" + tag, 1))

install_luxury_six_photos(output)
finalize_storefront(output)
install_catalog_search(output)
install_catalogue(output, package)
optimize_branches(output)
slim_cube_product_page(output)
publish_collections(output)
publish_holiday_offer(output)
publish_image_filenames(output)
prioritize_home_cover(output)
publish_android_download(output, repo / "android-releases" / "saad-store.apk")
publish_western_digits(output)

# Retain the legacy photo layout but scope saving restrictions to marked media.
# Product photos already carry their artwork. Do not fetch the unpublished
# overlay from every visible product card; it has never rendered here.
legacy_photo_css = (repo / "storefront-assets" / "storefront-photos.css").read_bytes()
watermark_start = legacy_photo_css.index(b"/* Attribute screenshots")
photo_layout = legacy_photo_css[watermark_start:]
unpublished_overlay = b'  background: url("saad-watermark-gold.webp") center / contain no-repeat;\n'
if photo_layout.count(unpublished_overlay) != 1:
    raise ValueError("Unexpected legacy photo overlay declaration")
photo_layout = photo_layout.replace(unpublished_overlay, b"", 1)
photo_watermark = asset(output, "storefront-photo-watermark.css", photo_layout)
media_guard = asset(output, "media-protection.js", (package / "media-protection.js").read_bytes())
media_style = asset(output, "media-protection.css", (package / "media-protection.css").read_bytes())
media_tags = f'<link rel="stylesheet" href="{media_style}">\n<script defer src="{media_guard}"></script>\n'
for page in output.rglob("*.html"):
    if page.relative_to(output).parts[0] in {"admin", "order-invoice"}:
        continue
    original = page.read_text(encoding="utf-8")
    html = re.sub(r"/assets/storefront-photos-[a-f0-9]+\.css", lambda _: photo_watermark, original)
    updated, replacements = re.subn(
        r'<script defer src="/assets/storefront-photos-[a-f0-9]+\.js"></script>', lambda _: media_tags, html
    )
    if not replacements and media_guard not in html:
        if "</head>" in html:
            updated = html.replace("</head>", media_tags + "</head>", 1)
        elif '<meta charset="utf-8">' in html:
            updated = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + media_tags, 1)
    if updated != original:
        page.write_text(updated, encoding="utf-8")

asset_links = output / ".well-known" / "assetlinks.json"
asset_links.parent.mkdir(exist_ok=True)
copyfile(package / "assetlinks.json", asset_links)

# Add public landing pages only after every generator has finished.
# Keep duplicate product aliases and the catalogue reader out of the sitemap.
sitemap = output / "sitemap.xml"
namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
ET.register_namespace("", namespace)
tree = ET.parse(sitemap)
root = tree.getroot()
loc_tag = f"{{{namespace}}}loc"
existing_locations = {entry.text for entry in root.iter(loc_tag)}
for route in (
    "catalogue/",
    "exhibitions/project-syria-2026/",
    "exhibitions/syria-build-2025/",
    "jacuzzis-bathtubs/",
    "kitchen-sinks/",
):
    url = f"https://saad1910.com/{route}"
    page = output / route / "index.html"
    if f'<link rel="canonical" href="{url}">' not in page.read_text(encoding="utf-8"):
        raise ValueError(f"Cannot index a page without its canonical URL: {route}")
    if url not in existing_locations:
        ET.SubElement(ET.SubElement(root, f"{{{namespace}}}url"), loc_tag).text = url
tree.write(sitemap, encoding="utf-8", xml_declaration=True)
install_meccanica(output)
install_solaris(output)
finish_basin_sections = install_goccia(output)
install_kitchen_sinks(output)
finish_basin_sections()
install_basin_batch(output)
install_tall_cobra(output)
install_curva(output)
install_search_metadata(output)
polish_basin(output)
install_kitchen_new_products(output)
from kron_shower import install_kron
install_kron(output)

# Customize only the homepage share card. Keep its browser title, search
# description, canonical URL, company name and cover image unchanged.
homepage = output / "index.html"
home_html = homepage.read_text(encoding="utf-8")
for field, text in (("title", "متجر سعد الإلكتروني"), ("description", "شيخ الحدادين")):
    home_html, count = re.subn(
        rf'<meta property="og:{field}" content="[^"]*">',
        lambda _: f'<meta property="og:{field}" content="{text}">',
        home_html,
    )
    if count != 1:
        raise ValueError(f"Expected exactly one homepage og:{field} tag")
    home_html, count = re.subn(
        rf'<meta name="twitter:{field}" content="[^"]*">',
        lambda _: f'<meta name="twitter:{field}" content="{text}">',
        home_html,
    )
    if not count:
        og_tag = f'<meta property="og:{field}" content="{text}">'
        home_html = home_html.replace(
            og_tag, og_tag + f'\n<meta name="twitter:{field}" content="{text}">', 1
        )
    elif count != 1:
        raise ValueError(f"Expected at most one homepage twitter:{field} tag")
homepage.write_text(home_html, encoding="utf-8")
install_home_clearance(output)
# Clearance uses the shared quantity controls. Apply existing sold-out flags after its pages exist.
install_clearance(output)
install_mixer_sets(output)
install_shattaf_listing(output)
install_store_back(output)
install_reviews(output, package)
print(f"Replaced {correct_whatsapp_icons(output)} legacy WhatsApp icons.")
install_heritage_page(output)
story_url = "https://saad1910.com/story/"
story_page = output / "story" / "index.html"
if f'<link rel="canonical" href="{story_url}">' not in story_page.read_text(encoding="utf-8"):
    raise ValueError("Cannot index the SAAD story without its canonical URL")
final_tree = ET.parse(sitemap)
final_root = final_tree.getroot()
if all(entry.text != story_url for entry in final_root.iter(loc_tag)):
    ET.SubElement(ET.SubElement(final_root, f"{{{namespace}}}url"), loc_tag).text = story_url
    final_tree.write(sitemap, encoding="utf-8", xml_declaration=True)
install_cobra_plus_album(output)
install_cobra_classic_album(output)
install_dinosaur_album(output)
install_pelle_album(output)
install_perle_album(output)
install_origini_album(output)
install_elevate_photos(output)
install_sea_shell_photos(output)
install_seven_photos(output)
install_dragon_photos(output)
install_wall_piano_photos(output)
install_morix_photos(output)
install_plaiting_photos(output)
install_ultra_l_photos(output)
install_antique_mixer_photos(output)
install_anello_photos(output)
install_slim_photos(output)
install_love_photos(output)
install_like_album(output)
install_waterfall_album(output)
install_avatar_album(output)
from ferrari_media import install_ferrari_photos
install_ferrari_photos(output)
image_pages, image_count = complete_image_sitemap(output)
print(f'Added {image_count} sitemap images across {image_pages} products.')
photo_pages, photo_labels, extra_photos, photo_maps = improve_image_search(output)
print(f"Audited {photo_pages} product pages, refined {photo_labels} image descriptions, and added {extra_photos} photos to {photo_maps} image sitemap entries.")

from cistern_prices import publish_cistern_prices
publish_cistern_prices(output)
publish_stock_availability(output)
publish_home_previews(output)
publish_private_invitation(output)
publish_store_policy(output)
publish_antique_collection(output)
install_discover_home(output)
install_bath_deck(output)
print(f"Added verified publication dates to {install_catalog_lastmod(output)} catalog sitemap entries.")


# Approved storefront navigation: keep the complete library on /collections/.
# The staff-only assistant is deliberately not linked from the public menu.
def install_discovery_navigation(output):
    home = output / "index.html"
    collections = output / "collections" / "index.html"
    home_html = home.read_text(encoding="utf-8")
    collections_html = collections.read_text(encoding="utf-8")
    home_section = '<section id="home">'
    grid_heading = '<div class="block"><h2>اكتشف عالم <bdi lang="en" dir="ltr">SAAD</bdi></h2>'
    clearance = re.compile(r'<(?:a|details) class="saad-clearance-teaser" id="clearance-preview"')
    if home_html.count(home_section) != 1 or home_html.count(grid_heading) != 1:
        raise ValueError("Unexpected homepage collection section")
    start = home_html.index(grid_heading, home_html.index(home_section))
    end = clearance.search(home_html, start)
    if not end:
        raise ValueError("Missing clearance card after homepage categories")
    block = home_html[start:end.start()].rstrip()
    if not block.endswith("</div></div>") or 'class="collections category-list collection-groups"' not in block:
        raise ValueError("Homepage category layout changed; refusing to remove unrelated content")
    library_link = '''<div class="saad-home-discover"><a class="saad-home-library" href="/collections/" dir="rtl">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="3.5" width="7" height="7" rx="1"/><rect x="13.5" y="3.5" width="7" height="7" rx="1"/><rect x="3.5" y="13.5" width="7" height="7" rx="1"/><rect x="13.5" y="13.5" width="7" height="7" rx="1"/></svg>
      <span><strong>تصفّح كل المجموعات</strong><small>مكتبة متجر سعد</small></span><i aria-hidden="true">←</i>
    </a></div>
    '''
    home_style = '''<style>
#home .saad-home-discover{margin:18px 18px 20px}
.saad-home-library{display:grid;grid-template-columns:29px 1fr 22px;gap:12px;align-items:center;text-align:right;padding:13px 15px;border:1px solid #735438;border-radius:13px;background:linear-gradient(100deg,#181410,#252019);color:#f3dec8;text-decoration:none}
.saad-home-library:focus-visible{outline:2px solid #dba780;outline-offset:3px}
.saad-home-library strong,.saad-home-library small{display:block}
.saad-home-library strong{font-size:15px;line-height:1.55}.saad-home-library small{font-size:11.5px;color:#c5a180;margin-top:3px}
.saad-home-library svg{width:24px;color:#d2a27d}.saad-home-library i{font-style:normal;text-align:center;color:#cda279}
</style>'''
    old_title = '<h1 data-screen-heading>المجموعات</h1>'
    if collections_html.count(old_title) != 1 or '/antique-collection/' not in collections_html:
        raise ValueError("Unexpected Collections title or missing Antique card")
    title = '<div class="saad-collection-masthead"><span>المجموعات</span><h1 data-screen-heading>اكتشف عالم <bdi lang="en" dir="ltr">SAAD</bdi></h1></div>'
    title_style = '''<style>
#collections .saad-collection-masthead{text-align:right;margin:4px 0 17px;padding:13px 1px 3px;color:#f5e5d4}
#collections .saad-collection-masthead>span{display:block;color:#ce9a75;font-size:12px;line-height:1.55;font-weight:650;margin-bottom:4px}
#collections .saad-collection-masthead h1{margin:0;color:#f4e3d1;font-size:clamp(26px,7vw,34px);line-height:1.28;font-weight:650;text-align:right}
#collections .saad-collection-masthead bdi{font-family:Georgia,serif;font-weight:400;letter-spacing:.085em;font-size:1.06em;display:inline-block;margin-inline-start:.12em}
</style>'''
    if home_html.count("</head>") != 1 or collections_html.count("</head>") != 1:
        raise ValueError("Unexpected HTML header")
    home_html = (home_html[:start] + library_link + home_html[end.start():]).replace("</head>", home_style + "\n</head>", 1)
    collections_html = collections_html.replace(old_title, title, 1).replace("</head>", title_style + "\n</head>", 1)
    home.write_text(home_html, encoding="utf-8")
    collections.write_text(collections_html, encoding="utf-8")

install_discovery_navigation(output)

# The public assistant is verified independently on /assistant/. Load it only on demand.
def install_customer_assistant_entry(output):
    from home_showcase import asset
    path = output / "index.html"
    page = path.read_text(encoding="utf-8")
    shelf = '<div class="saad-home-discover">'
    if page.count(shelf) != 1 or page.count('</body>') != 1 or page.count('</head>') != 1:
        raise ValueError("Missing or repeated storefront discovery shelf")
    markup = (Path(__file__).with_name("customer-assistant") / "entry.html").read_text(encoding="utf-8")
    entry, sep, body = markup.partition('<dialog id="saad-customer-assistant"')
    if not sep or '/?assistant=1' not in entry:
        raise ValueError("Malformed customer assistant entry")
    media = Path(__file__).with_name("customer-assistant")
    stylesheet = asset(output, "customer-assistant-entry.css", (media / "entry.css").read_bytes())
    accessory_photos = {}
    accessory_source = Path(__file__).with_name("bathroom-accessories") / "products.json"
    for product in json.loads(accessory_source.read_text(encoding="utf-8")):
        slug = product["slug"]
        if not (output / slug / "index.html").is_file():
            raise ValueError(f"Missing SAAD AI accessory destination {slug}")
        accessory_photos[slug] = {key: "/assets/" + file for key, file in product["finishes"].items()
                                  if (output / "assets" / file).is_file()}
    enhancement = ("const SAAD_ACCESSORY_PHOTOS = " + json.dumps(accessory_photos, separators=(",", ":")) + ";\n").encode()
    from stock_availability import OUT_OF_STOCK
    enhancement += ("const SAAD_COLOR_FALLBACK_STOCK = " + json.dumps(OUT_OF_STOCK, separators=(",", ":")) + ";\n").encode()
    faq = json.loads((media / "approved-faq.json").read_text(encoding="utf-8"))
    if (len(faq) != 50 or len({row.get("id") for row in faq}) != 50
            or any(not row.get("question") or not row.get("answer") for row in faq)):
        raise ValueError("Expected 50 distinct approved SAAD AI FAQs")
    enhancement += ("const SAAD_APPROVED_KNOWLEDGE = " + json.dumps(faq, ensure_ascii=False, separators=(",", ":")) + ";\n").encode()
    enhancement += (media / "approved-faq.js").read_bytes() + b"\n"
    # Build matching rows from the same catalog used by product pages and checkout.
    import subprocess
    from stock_availability import CATALOG, stock_key
    catalog_url, = set(CATALOG.findall(page))
    records = json.loads(subprocess.check_output(
        ["node", str(Path(__file__).with_name("private-invitation") / "catalog.cjs"),
         str(output / catalog_url[1:]), "--include-path"], encoding="utf-8"))
    import unicodedata
    def model_key(value):
        value = unicodedata.normalize("NFKC", value).lower()
        value = re.sub(r"[\u064b-\u065f\u0670ـ]", "", value)
        value = value.translate(str.maketrans("أإآ٠١٢٣٤٥٦٧٨٩", "ااا0123456789"))
        return " ".join(re.sub(r"[^\w]+|_", " ", value).split())
    named = {
        "basin-ss-320": ("ss 320", "ss320"),
        "basin-5109": ("5109",), "basin-mk": ("mk",), "basin-he": ("he",),
        "basin-go-232b": ("go 232b", "go232b"), "basin-go-232y": ("go 232y", "go232y"),
        "basin-mil-333": ("mil 333", "mil333"), "tall-tasto": ("تاستو", "tasto"),
        "clearance-basin-2023ch": ("2023ch", "2023 ch"),
        "clearance-tall-basin-le-satin": ("توب le", "le tall basin mixer", "le"),
        "sr-deck-kitchen-faucet": ("شك sr", "sr deck", "حنفية مجلى شك sr"),
        "sr-wall-kitchen-faucet": ("جدارية sr", "sr wall", "حنفية مجلى جدارية sr"),
        "gro-cube-kitchen-faucet": ("كيوب gro", "gro cube", "حنفية مجلى شك كيوب gro"),
        "java-mix-cube-kitchen-mixer": ("خلاط مجلى كيوب شك جافا", "جافا كيوب شك", "java mix cube"),
        "tall-goccia": ("توب غوتشيا", "غوتشيا توب", "tall mixer goccia"),
    }
    generic = set("خلاط خلاطات حنفية مغسلة مجلى توب ديكور mixer faucet basin kitchen tall chrome black gray white gold shower bath سعد جديد شاور دوش جرن حمام تواليت كروم اسود رمادي ابيض ذهبي ستانلس بلور مطفي ظاهرة ظاهري دفن".split())
    model_index = []
    for sku, record in records.items():
        dest = record.get("path") or "/" + sku + "/"
        if not re.fullmatch(r"/(?:[a-z0-9-]+/)+", dest) or not (output / dest.strip("/") / "index.html").is_file():
            continue
        page_text = (output / dest.strip("/") / "index.html").read_text(encoding="utf-8")
        blocked = OUT_OF_STOCK.get(sku, [])
        if blocked is None:
            continue
        blocked_keys = {stock_key(f) for f in blocked}
        finishes = []
        for finish, price in record["prices"].items():
            img = record["images"].get(finish)
            if img and img.startswith("/assets/") and (output / img[1:]).is_file() and stock_key(finish) not in blocked_keys:
                finishes.append([finish, round(price*100), img])
        if not finishes:
            continue
        keys = set(map(model_key, named.get(sku, ())))
        for label in re.split(r"\s[·—]\s", record["name"]):
            line = model_key(label)
            if line and any(word not in generic for word in line.split()) and len(line)>5:
                keys.add(line)
            for code in re.findall(r"(?<![a-z0-9])(?:[a-z]{1,5} ?)?\d{3,}[a-z0-9]*(?![a-z0-9])", line):
                if not code.isdigit() or len(code)>=4 and not code.startswith(("19", "20")):
                    keys.add(code)
                    if " " in code:
                        keys.add(code.replace(" ", ""))
        for raw in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', page_text, re.S):
            try:
                obj = json.loads(raw)
            except ValueError:
                continue
            if not isinstance(obj, dict):
                continue
            code = model_key(obj.get("sku") or obj.get("productGroupID") or "")
            if re.fullmatch(r"[a-z0-9 ]{3,26}", code) and any(x.isdigit() for x in code):
                keys.update((code, code.replace(" ", "")))
        if keys:
            model_index.append({"sku":sku,"keys":sorted(keys),"name":record["name"],"url":dest,"finishes":finishes})
    if len(model_index) < 280:
        raise ValueError("Incomplete SAAD AI exact-model index")
    index_url = asset(output, "customer-assistant-model-index.json", json.dumps(model_index, ensure_ascii=False, separators=(",", ":")).encode())
    enhancement += ("const SAAD_MODEL_INDEX_URL = " + json.dumps(index_url) + ";\n").encode()
    enhancement += (media / "catalog-models.js").read_bytes() + b"\n"
    matching = {}
    for sku, record in records.items():
        name = record["name"]
        if sku.endswith("-concealed-shower") and not sku.startswith("grohe-"):
            role = "concealedShower"
        elif sku.endswith("-concealed-basin") or sku == "st-122dg":
            role = "concealedBasin"
        elif sku in {"java-mix-mini-basin-mixer", "java-aura-mini", "java-nova-mini"}:
            role = "surfaceBasin"
        elif re.search(r"خلاط (?:برم )?بانيو|\bBath Mixer\b", name, re.I) and not re.search("دفن|أرضي|أرضية", name):
            role = "surfaceBath"
        else:
            continue
        destination = record.get("path") or "/" + sku + "/"
        if (not re.fullmatch(r"/(?:[a-z0-9-]+/)+", destination)
                or not (output / destination.strip("/") / "index.html").is_file()):
            continue
        blocked = OUT_OF_STOCK.get(sku, [])
        if blocked is None:
            continue
        for finish, price in record["prices"].items():
            image = record["images"].get(finish)
            if not image or not (output / image[1:]).is_file() or stock_key(finish) in {stock_key(f) for f in blocked}:
                continue
            matching.setdefault(role, []).append({
                "sku": sku, "name": name, "variant": finish, "cents": round(price * 100),
                "image": image, "url": destination,
            })
    if any(not matching.get(role) for role in ("surfaceBath", "surfaceBasin", "concealedShower", "concealedBasin")):
        raise ValueError("Incomplete SAAD AI catalog matching rows")
    enhancement += ("const SAAD_MATCHING_CATALOG = " + json.dumps(matching, ensure_ascii=False, separators=(",", ":")) + ";\n").encode()
    enhancement += (media / "shower-photos.js").read_bytes() + b"\n"
    script = asset(output, "customer-assistant-entry.js", enhancement + (media / "entry.js").read_bytes())
    page = page.replace(shelf, shelf + entry, 1)
    page = page.replace('</head>', f'<link rel="stylesheet" href="{stylesheet}">\n</head>', 1)
    page = page.replace('</body>', sep + body + f'\n<script defer src="{script}"></script>\n</body>', 1)
    path.write_text(page, encoding="utf-8")

install_customer_assistant_entry(output)

from washbasin_cards import install_washbasin_cards
install_washbasin_cards(output)
expose_store_back(output)
from bathroom_choice_cards import install_bathroom_choice_cards
install_bathroom_choice_cards(output)
from encastre_blueprint import install_encastre_blueprint
install_encastre_blueprint(output)

# Refuse to ship any old sale copy, even on hidden or legacy markup.
retired_offer = re.compile(r'<aside\b[^>]*\bdata-holiday-banner\b|حسم عيد تحرير سوريا|عرض عيد تحرير سوريا|بفرحة التحرير')
leftovers = [str(file.relative_to(output)) for file in output.rglob("*.html")
             if retired_offer.search(file.read_text(encoding="utf-8"))]
if leftovers:
    raise ValueError(f"Retired Liberation sale copy still present: {', '.join(leftovers[:20])}")

from search_integrity import apply_search_integrity
updated_snippets, duplicate_images = apply_search_integrity(output)
print(f"Refined {updated_snippets} distinct meta descriptions and removed {duplicate_images} duplicate image sitemap entries.")

# Refresh the black 10088 gallery dimensions; the other finishes stay square.
_black_10088_dimensions = re.compile(
    r'(data-gallery-src="/assets/str-basin-black-[1-5]\.webp" )'
    r'data-width="1536" data-height="1536"'
)
for _page in output.rglob("index.html"):
    _source = _page.read_text(encoding="utf-8")
    _updated = _black_10088_dimensions.sub(
        r'\1data-width="790" data-height="988"', _source
    )
    if _updated != _source:
        _page.write_text(_updated, encoding="utf-8")

# Fresh image URLs prevent cached, pre-update photos from reappearing.
publish_versioned_photos(output, (
    "str-basin-black-1.webp",
    "str-basin-black-2.webp",
    "str-basin-black-3.webp",
    "str-basin-black-4.webp",
    "str-basin-black-5.webp",
    "st47454-basin-gray.webp",
    "cabinet-z605-black.webp",
    "cabinet-z605-white.webp",
    "cabinet-a630-greige.webp",
    "cabinet-a630-white.webp",
    "cabinet-a630-black.webp",
    "cabinet-vivion-charcoal-grey.webp",
    "cabinet-vivion-dube-white.webp",
    "cabinet-v13-white.webp",
    "cabinet-b604-white-oak.webp",
    "cabinet-b604-black-oak.webp",
    "p005-decorative-vessel-basin-pink-signed-01.webp",
    "b005-decorative-vessel-basin-black-signed-01.webp",
    "y005-decorative-vessel-basin-gray-signed-01.webp",
    "cabinet-a609-black.webp",
    "cabinet-a609-ivore.webp",
    "cabinet-a609-white.webp",
    "cabinet-a611-black.webp",
    "cabinet-a611-white.webp",
    "cabinet-a619-black.webp",
    "cabinet-a619-gray.webp",
    "cabinet-a619-white.webp",
    "cabinet-a621-black.webp",
    "cabinet-a621-creamy.webp",
    "cabinet-a621-gray.webp",
    "cabinet-a621-oil.webp",
    "cabinet-a621-white.webp",
    "cabinet-a624-black.webp",
    "cabinet-a624-greige.webp",
    "cabinet-a624-white.webp",
    "cabinet-b630-black.webp",
    "cabinet-b630-gray.webp",
    "cabinet-b630-white.webp",
    "cabinet-d608-black-top.webp",
    "cabinet-d608-oil.webp",
    "cabinet-d608-white.webp",
    "cabinet-golf-charcoal-gray.webp",
    "cabinet-golf-white.webp",
    "cabinet-l101-w-white.webp",
    "cabinet-l601-w-white.webp",
    "cabinet-l800-black.webp",
    "cabinet-l800-charcoal-gray.webp",
    "cabinet-l800-white.webp",
    "cabinet-l850-h-charcoal-gray-walnut.webp",
    "cabinet-omega-charcoal-gray.webp",
    "cabinet-omega-green.webp",
    "cabinet-omega-white.webp",
    "cabinet-s-t5030-black.webp",
    "cabinet-s-t5030-white.webp",
    "cabinet-v1-leather-black.webp",
    "cabinet-v20-black-gold-90x50.webp",
    "cabinet-v24-gray.webp",
))

cabinet_page = output / "cabinet-luxury" / "index.html"
cabinet_html = cabinet_page.read_text(encoding="utf-8")
if '<section class="panel" id="cabinet-luxury">' not in cabinet_html or cabinet_html.count('<meta charset="utf-8">') != 1:
    raise ValueError("Cabinet luxury section or charset missing")
cabinet_card_css = asset(output, "cabinet-card-layout.css", (package / "cabinet_card_layout.css").read_bytes())
cabinet_page.write_text(cabinet_html.replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<link rel="stylesheet" href="{cabinet_card_css}">', 1), encoding="utf-8")

from product_variant_metadata import publish_product_variant_metadata
print(f"Published {publish_product_variant_metadata(output)} structured offers on selected product pages.")

from storefront_navigation_refresh import publish_navigation_refresh
publish_navigation_refresh(output)

from home_clearance_rail import install_collections_clearance_rail
print(f"Published {install_collections_clearance_rail(output)} clearance cards at the end of Collections.")

print(f"Prepared {len(manifest)} verified storefront files and the custom 404 page.")

# Keep the existing five-link storefront bar fixed to the visible screen.
def pin_storefront_bottom_navigation(output):
    nav = re.compile(r'<nav(?=[\s>])[^>]*\bclass="([^"]*)"[^>]*>', re.I)
    css = """nav.nav[data-saad-bottom-nav] {
  position: fixed;
  inset-inline: 0;
  bottom: var(--saad-bottom-nav-offset, 0px);
  width: min(100%, 490px);
  margin: 0 auto;
  transform: translateZ(0);
}
@media (min-width:700px) {
  .app:has(> nav[data-saad-bottom-nav]) { padding-bottom: 88px; }
}
"""
    script = """(() => {
  const bar = document.querySelector('nav[data-saad-bottom-nav]');
  const viewport = window.visualViewport;
  if (!bar || !viewport) return;
  let applied = 0, pending = 0;
  function align() {
    pending = 0;
    const rect = bar.getBoundingClientRect();
    const active = document.activeElement;
    const typing = active && (active.isContentEditable ||
      active.matches('textarea, input:not([type]), input:is([type=search],[type=text],[type=tel],[type=email],[type=password],[type=url],[type=number])'));
    const delta = Math.round(rect.bottom + applied - viewport.offsetTop - viewport.height);
    // Do not float the bar above the on-screen keyboard or follow pinch zoom.
    // Read the actual fixed edge so Safari versions that already place it
    // correctly do not receive a second adjustment.
    const next = rect.height && !typing && Math.abs(viewport.scale - 1) < 0.02 &&
      delta >= 2 && delta <= 160 ? delta : 0;
    if (next !== applied) {
      applied = next;
      bar.style.setProperty('--saad-bottom-nav-offset', next + 'px');
    }
  }
  function queue() {
    if (!pending) pending = requestAnimationFrame(align);
  }
  viewport.addEventListener('resize', queue, {passive: true});
  viewport.addEventListener('scroll', queue, {passive: true});
  window.addEventListener('resize', queue, {passive: true});
  window.addEventListener('pageshow', queue);
  document.addEventListener('focusin', queue);
  document.addEventListener('focusout', queue);
  queue();
})();
"""
    style_url = asset(output, "saad-bottom-nav.css", css.encode())
    script_url = asset(output, "saad-bottom-nav.js", script.encode())
    tags = f'<link rel="stylesheet" href="{style_url}">\n<script defer src="{script_url}"></script>\n'
    count = 0
    for page in output.rglob("*.html"):
        if page.relative_to(output).parts[0] in {"admin", "order-invoice"}:
            continue
        html = page.read_text(encoding="utf-8")
        matches = [m for m in nav.finditer(html) if "nav" in m[1].split()]
        if not matches:
            continue
        if len(matches) != 1:
            raise ValueError(f"Unexpected storefront navigation markup: {page.relative_to(output)}")
        bar = matches[0]
        updated = html[:bar.end()-1] + " data-saad-bottom-nav>" + html[bar.end():]
        charset = '<meta charset="utf-8">'
        if updated.count("</head>") == 1:
            updated = updated.replace("</head>", tags + "</head>", 1)
        elif "</head>" not in updated and updated.count(charset) == 1:
            # Older product templates use the HTML parser's implicit head.
            updated = updated.replace(charset, charset + "\n" + tags, 1)
        else:
            raise ValueError(f"Unexpected document head: {page.relative_to(output)}")
        page.write_text(updated, encoding="utf-8")
        count += 1
    if count < 350:
        raise ValueError(f"Storefront bottom navigation coverage dropped to {count} pages")
    return count

print(f"Pinned the storefront bottom navigation on {pin_storefront_bottom_navigation(output)} pages.")

from shower_photo_refresh import publish_shower_photo_refresh
print(f"Published {publish_shower_photo_refresh(output)} approved concealed shower photos.")

# Keep the shower grid, focus order and its ItemList in the approved reverse order.
def reverse_concealed_shower_cards(output):
    panel = re.compile(r'<section\b[^>]*\bid="concealed-shower-mixer"[^>]*>.*?</section>', re.S)
    card = re.compile(r'<a class="hero mixer-product" href="(/[^"]+/)"[^>]*>.*?</a>', re.S)
    img = re.compile(r'<img\b[^>]*>')
    load_attr = re.compile(r'\s+(?:fetchpriority|loading)="[^"]*"')
    schema = re.compile(r'(<script\b[^>]*\btype="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)
    route = "concealed-shower-mixer"
    category = output / route / "index.html"
    start = panel.search(category.read_text(encoding="utf-8"))
    if not start:
        raise ValueError("Missing the concealed shower grid")
    original_order = [m[1] for m in card.finditer(start[0])]
    if len(original_order) != 10 or len(set(original_order)) != 10 or (
        original_order[0], original_order[-1]
    ) != ("/sphere-2-outlet-concealed-shower/", "/velato-concealed-shower/"):
        raise ValueError(f"Unexpected concealed shower grid: {original_order}")

    def flip_panel(match):
        source = match[0]
        cards = list(card.finditer(source))
        if [m[1] for m in cards] != original_order:
            raise ValueError("Concealed shower templates disagree on the model order")
        reversed_cards = iter(reversed(cards))

        def transplant(slot):
            other = next(reversed_cards)[0]
            slot_img = img.search(slot[0])
            if not slot_img:
                raise ValueError(f"Missing card image for {slot[1]}")
            attrs = "".join(load_attr.findall(slot_img[0]))
            # Loading priorities belong to the position, not to the old model.
            return img.sub(lambda m: load_attr.sub("", m[0])[:-1] + attrs + ">", other, count=1)

        return card.sub(transplant, source)

    def flip_schema(match):
        data = json.loads(match[2])
        if not isinstance(data, dict) or data.get("@type") != "CollectionPage":
            return match[0]
        items = data.get("mainEntity", {}).get("itemListElement", [])
        if [i["url"] for i in items] != ["https://saad1910.com" + p for p in original_order]:
            raise ValueError("The concealed shower ItemList does not match the grid")
        data["mainEntity"]["itemListElement"] = [
            {**entry, "position": i} for i, entry in enumerate(reversed(items), 1)
        ]
        return match[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + match[3]

    count = 0
    for page in output.rglob("index.html"):
        source = page.read_text(encoding="utf-8")
        updated, hits = panel.subn(flip_panel, source)
        if not hits:
            continue
        if hits != 1:
            raise ValueError(f"More than one shower grid on {page.relative_to(output)}")
        if page == category:
            updated = schema.sub(flip_schema, updated)
        page.write_text(updated, encoding="utf-8")
        count += 1
    return count

print(f"Reversed only the concealed shower model grid in {reverse_concealed_shower_cards(output)} storefront templates.")

# Product pages open on an actual finish photo, not the exterior card's cover.
from card_only_cover import install_card_only_covers
_cover_stats = install_card_only_covers(output)
print(f"Separated exterior covers on {_cover_stats['explicit'] + _cover_stats['variants']} product pages.")

# Owner-approved display name for this card, without changing its detail page or SKU.
from basin_card_labels import rename_vessel_9491c_card
print(f"Renamed only the vessel 9491C card in {rename_vessel_9491c_card(output)} storefront templates.")

# This editorial cover applies only to SEVEN listing cards, never to its gallery.
from seven_card_cover import install_seven_card_cover
print(f"Refreshed SEVEN's exterior cover in {install_seven_card_cover(output)} storefront templates.")

# Owner-approved presentation: on each Smart Shower model keep the color selector
# immediately beneath the title (and any origin badge), before the description.
def move_smart_shower_colors(output):
    section = lambda key: re.compile(r'<section\b[^>]*\bid="' + re.escape(key) + r'"[^>]*>.*?</section>', re.S)
    category = (output / "smart-showers/index.html").read_text(encoding="utf-8")
    grid, = section('showers').finditer(category)
    slugs = re.findall(r'<a class="hero mixer-product" href="/([a-z0-9-]+)/"[^>]*>', grid[0])
    if len(slugs) != len(set(slugs)) or not {'shower-ferrari','shower-kron','shower-midas'} <= set(slugs):
        raise ValueError('Unexpected Smart Shower grid')
    title = re.compile(r'<div class="product-title-row"[^>]*>.*?</div>(?:\s*<span class="velato-origin"[^>]*>.*?</span>)?', re.S)
    color = re.compile(r'<p[^>]*>اختر اللون</p>\s*<div class="options"[^>]*>.*?</div>', re.S)
    moved = 0
    for slug in slugs:
        page = output / slug / 'index.html'
        doc = page.read_text(encoding='utf-8')
        panel, = section(slug).finditer(doc)
        head, = title.finditer(panel[0])
        options, = color.finditer(panel[0])
        if 'data-color=' not in options[0] or head.end() > options.start():
            raise ValueError(f'Unexpected Smart Shower color picker for {slug}')
        summary = panel[0].find('<div class="product-summary">')
        if not (head.end() <= summary < options.start()):
            # Already correctly positioned: retain it, but reject other layouts.
            if head.end() <= options.start() < summary:
                continue
            raise ValueError(f'Unexpected Smart Shower product description for {slug}')
        body = panel[0][:head.end()] + '\n        ' + options[0] + panel[0][head.end():options.start()] + panel[0][options.end():]
        updated = doc[:panel.start()] + body + doc[panel.end():]
        page.write_text(updated, encoding='utf-8')
        moved += 1
    return moved

print(f'Moved finish pickers under title on {move_smart_shower_colors(output)} Smart Shower models.')
