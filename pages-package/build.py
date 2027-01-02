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
# Catalogue pages are installed after the storefront analytics pass; tag only the public chooser and reader.
for catalogue_name in ("index.html", "read.html"):
    catalogue_page = output / "catalogue" / catalogue_name
    catalogue_html = catalogue_page.read_bytes()
    catalogue_charset = b'<meta charset="utf-8">'
    if catalogue_html.count(catalogue_charset) != 1 or b"store-analytics-" in catalogue_html:
        raise ValueError(f"Unexpected catalogue analytics state: {catalogue_page.relative_to(output)}")
    catalogue_page.write_bytes(catalogue_html.replace(catalogue_charset, catalogue_charset + b"\n" + tag.encode("utf-8"), 1))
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


# Syrian buyer-language descriptions, scoped to canonical storefront pages.
# Only name=description is modified; product names, titles, artwork, layout,
# structured offers, stock, price, URL and the body remain byte-for-byte unchanged.
def enrich_syrian_catalog_descriptions(output):
    import unicodedata
    from html import unescape, escape
    from urllib.parse import urlsplit
    from catalog_search_copy import FINISHES
    from search_integrity import GERMAN_SEARCH_SNIPPETS

    host = 'https://saad1910.com'
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    meta = re.compile(r'(<meta\s+name="description"\s+content=")([^"]*)(")',re.I)
    ld = re.compile(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',re.S)
    def norm(text):
        s=unicodedata.normalize('NFKD',str(text)).casefold()
        s=''.join(c for c in s if not unicodedata.combining(c))
        s=s.replace('ى','ي').replace('ـ','').replace('دهبي','ذهبي').replace('روز جولد','روز غولد')
        s=' '.join(''.join(c if c.isalnum() else ' ' for c in s).split())
        return re.sub(r'\bاسود مت\b','اسود مطفي',s)
    def clean(markup):
        return ' '.join(unescape(re.sub(r'<[^>]+>',' ',str(markup))).split())
    def alias_for(slug,name,description):
        n=norm(name); key=slug.lower(); text=norm(description)
        has=lambda word: (' '+norm(word)+' ') in (' '+n+' ')
        if has('قلب دفن') or has('قلب خلاط') or 'concealed-body' in key:return 'جسم خلاط دفن'
        if 'pop-up' in key or has('صباب تصريف'):return 'صباب مغسلة كبس' if 'pop-up' in key or 'كبس' in n else 'صباب تصريف'
        if 'basin-mixer' in key or has('خلاط مغسلة') or has('حنفية مغسلة') or 'basin mixer' in n or 'tall mixer' in n:
            if has('دفن') or 'concealed' in key or 'concealed' in n: return 'حنفية مغسلة دفن'
            if has('جداري') or 'wall' in key: return 'حنفية مغسلة جدارية'
            if has('أرضي') or 'freestanding' in n: return 'حنفية مغسلة أرضية'
            if has('سقفي'):return 'خلاط مغسلة سقفي'
            if has('توب') or has('طويل') or 'tall' in key or 'tall mixer' in n: return 'حنفية مغسلة مرتفعة'
            return 'حنفية حوض المغسلة'
        if 'kitchen-mixer' in key or 'kitchen-faucet' in key or has('خلاط مجلى') or has('حنفية مجلى'):
            if 'drinking' in n or key.startswith('sr-'): return 'حنفية فلتر مياه للمجلى'
            if has('جداري') or 'wall' in key:return 'حنفية مجلى جدارية'
            if has('سحب') or 'pull out' in n:return 'حنفية مجلى سحب'
            if has('شك') or 'deck' in key:return 'حنفية مجلى شك'
            return 'حنفية مجلى مطبخ'
        if has('خلاط بانيو') or 'bath-mixer' in key:return 'خلاط حمام أرضي' if has('أرضي') else 'خلاط حمام'
        if has('خلاط تواليت') or 'toilet-mixer' in key:return 'خلاط شطاف دفن' if has('دفن') else 'خلاط شطاف'
        if has('خلاط بيديه') or 'bidet-mixer' in key:return 'حنفية بيديه'
        if has('خلاط شطاف'):return 'خلاط تواليت'
        if has('خلاط برم'):return 'حنفية برم'
        if has('خلاط جداري') or 'wall-mixer' in key:return 'خلاط حائط'
        if has('خلاط'):return ''
        if 'industrial-stainless-steel-sink' in key or 'piano-five-function' in key or 'smart-seven-key-sink' in key or has('حوض مجلى') or has('مجلى مطبخ'):
            return 'مجلى مطبخ ستانلس' if any(w in text or w in n for w in ('ستانلس','stainless','ستانليس')) else 'حوض مجلى مطبخ'
        if has('رأس دش') or has('طاسة دش') or 'head-shower' in key:return 'طاسة شاور'
        if has('سماعة دش') or 'hand-shower' in key:return 'سماعة دوش'
        if has('بار دوش') or has('بار شاور') or 'shower-bar' in key:return 'بار شاور للحمام'
        if has('غرفة شاور') or 'shower-cabin' in key or 'shower-enclosure' in key:return 'بكادوش حمام'
        if has('أرضية شاور') or 'shower-tray' in key:return 'قاعدة بكادوش'
        if has('قلب دفن') or has('قلب خلاط') or 'concealed-body' in key:return 'جسم خلاط دفن'
        if has('بياض كروهي'):return 'واجهة تحكم خلاط دفن'
        if has('مخرج دش') or has('مخرج دفن'):return 'مخرج مياه شاور'
        if has('مصب بانيو'):return 'فوهة بانيو'
        if has('مصب دوش'):return 'مصب شاور'
        if has('جيت شاور') or has('بخاخ مساج'):return 'رشاش مساج شاور'
        if has('ساعد شاور'):return 'ذراع طاسة الشاور'
        if has('شاور دفن') or has('طقم شاور') or has('طقم دش'):return 'نظام دوش دفن' if 'دفن' in n or 'concealed' in key else 'طقم دوش حمام'
        if key.startswith('shower-') or has('سيستم شاور') or has('شاور سمارت') or has('شاور بيانو') or has('شاور ميلانو'):return 'نظام دوش حمام'
        if has('جاكوزي'):return 'حوض استحمام جاكوزي'
        if has('بانيو'):return 'حوض استحمام'
        if has('كرسي تواليت') or key.startswith(('wall-toilet-','floor-toilet-')):
            if 'wall-toilet-' in key or has('معلق'):return 'كرسي حمام معلق'
            if 'floor-toilet-' in key or has('أرضي'):return 'كرسي حمام أرضي'
            return 'كرسي حمام'
        if has('جرن مغسلة') or has('جرن حمام') or 'decorative-vessel-basin' in key:return 'حوض مغسلة ديكور' if 'ديكور' in n or 'decorative' in key else 'جرن مغسلة حمام'
        if has('مغسلة برميل') or 'freestanding-basin' in key:return 'مغسلة حمام أرضية'
        if has('مغسلة وضوء'):return 'حوض وضوء'
        if 'cabinet-' in key or 'خزانة' in n:return 'خزانة حمام مع مغسلة'
        if has('مغسلة غرانيت'):return 'مغسلة جرانيت حمام'
        if has('مغسلة بورسلان'):return 'مغسلة حمام بورسلان'
        if has('مغسلة معلقة'):return 'مغسلة حمام جدارية'
        if has('مغسلة'):return 'حوض مغسلة حمام'
        if has('مرآة') or 'mirror' in key:return 'مراية حمام'
        if 'pop-up' in key or has('صباب تصريف'):return 'صباب مغسلة كبس' if 'pop-up' in key or 'كبس' in n else 'صباب تصريف'
        if has('صفاية') or has('مصفاة') or 'drain' in key:return 'مصفاية حمام خطية' if 'linear' in key or has('خطية') else 'مصفاية أرضية حمام'
        if has('غطاء ريكار'):return 'غطاء تصريف أرضية الحمام'
        if has('محبس زاوية'):return 'سكورة زاوية'
        if has('محبس'):return 'محبس مياه'
        if has('شطاف') or has('شطافة') or 'sprayer' in key:return 'شطافة حمام'
        if has('رف شامبو'):return 'رف حمام للشامبو'
        if has('حامل مناشف') or has('رف مناشف'):return 'حامل فوط حمام'
        if has('حامل برنص'):return 'علاقة برنص الحمام'
        if has('موزع صابون'):return 'موزع صابون سائل للمجلى والمغسلة' if 'deck-mount' in key else 'موزع صابون سائل للحمام'
        if has('فرشاية تواليت'):return 'فرشاة تنظيف كرسي الحمام'
        if has('قاعدة فراشي'):return 'حامل فراشي الأسنان'
        if has('وراقة محارم'):return 'حامل محارم حمام'
        if has('كبسة'):return 'زر خزان دفن'
        if has('خزان دفن'):return 'خزان كرسي تواليت معلق'
        if has('طقم إكسسوارات'):return 'إكسسوارات حمام'
        if has('طقم دفن'):return 'طقم خلاطات دفن للحمام'
        if has('رف تجفيف'):return 'رف تنشيف فوق المجلى'
        if has('لوح تقطيع'):return 'لوح تقطيع للمجلى'
        if has('سلة فواكه'):return 'مصفاية خضار وفواكه للمجلى'
        if has('غسالة أكواب') or 'cup-washer' in key:return 'غسالة كاسات للمجلى'
        if has('حنفية غاز') or 'pot-filler' in key:return 'حنفية تعبئة الطناجر فوق الغاز'
        if has('حنفية جرن'):return 'حنفية مغسلة'
        return ''
    def get_colors(product):
        raw=product.get('color',[])
        values=raw if isinstance(raw,list) else [raw]
        if not values and isinstance(product.get('hasVariant'),list):values=[v.get('color') for v in product['hasVariant'] if isinstance(v,dict)]
        result=[]
        for v in values:
            if not isinstance(v,str):continue
            for value in re.split(r'\s*/\s*',v):
                value=value.strip()
                if not value or value.casefold() in ('standard','default','unknown','one size') or re.search(r'\d',value):continue
                # Preserve actual two-tone finishes; never split them into separately orderable colors.
                parts=[p.strip() for p in re.split(r'\s*&\s*',value)]
                translated=[]
                for part in parts:
                    label=FINISHES.get(part.casefold())
                    if not label and not re.search(r'[\u0600-\u06ff]',part):break
                    translated.append(label or part)
                if len(translated)!=len(parts):continue
                ar=' و'.join(translated)
                if not any(norm(ar)==norm(a) for a,b in result):result.append((ar,value))
        return result
    def get_size(product):
        raw=product.get('size',[]);values=raw if isinstance(raw,list) else [raw]
        sizes=[]
        for value in values:
            if not isinstance(value,str):continue
            for s in re.findall(r'\d+(?:[.,]\d+)?\s*[xX×]\s*\d+(?:[.,]\d+)?(?:\s*[xX×]\s*\d+(?:[.,]\d+)?)?\s*(?:cm|سم)',value,re.I):
                s=re.sub(r'\s*[xX×]\s*','×',s).replace('cm','سم');sizes.append(s)
        return list(dict.fromkeys(sizes))
    def actual_origin(product, own):
        origin=product.get('countryOfOrigin');country=origin.get('name') if isinstance(origin,dict) else origin
        # Some owner-labelled Italian products have an actual origin badge but
        # old Product JSON-LD does not yet include countryOfOrigin. Use only a
        # real badge from the active product section; never a brand/logo or a
        # country name elsewhere on the page.
        badges = re.findall(r'<(?:span|p|small)\b[^>]*\bclass=\"[^\"]*\borigin\b[^\"]*\"[^>]*>(.*?)</(?:span|p|small)>',own,re.S)
        badge_text=' '.join(norm(clean(b)) for b in badges)
        badge = 'Italy' if ('made in italy' in badge_text or 'صنع في ايطاليا' in badge_text) else 'Germany' if ('made in germany' in badge_text or 'صنع في المانيا' in badge_text) else None
        if country is None and badge:country=badge
        if country not in ('Germany','Italy') or (badge and badge!=country): return '',country
        visible=norm(clean(own))
        words=('made in germany','صنع في المانيا','صناعة المانية','الماني') if country=='Germany' else ('made in italy','صنع في ايطاليا','صناعة ايطالية','ايطالي')
        return (('ألماني' if country=='Germany' else 'إيطالي') if any(norm(w) in visible for w in words) else ''),country
    def female(alias):
        return alias.startswith(('حنفية','مغسلة','مراية','مصفاية','شطافة','قاعدة','فرشاة','علاقة','سلة','غسالة','واجهة','فوهة','طاسة','سماعة','سكورة','خزانة'))
    def remove_other_origin(text, country):
        if country in ('Italy','Germany'):return text
        # No new search targeting of third-country origins. Keep all existing product data/body.
        original=text
        text=re.sub(r'(?:[،.؛]\s*)?\bMade in (?:China|Turkey|Türkiye|Spain|India|Taiwan|Vietnam|France|Japan|Korea)\b','',text,flags=re.I)
        text=re.sub(r'(?:[،.؛]\s*)?(?:صُنع|صنع|صناعة)\s+(?:في\s+)?(?:الصين|تركيا|إسبانيا|اسبانيا|الهند|تايوان|فيتنام|فرنسا|اليابان|كوريا)(?=[\s،.؛]|$)','',text)
        return text.strip(' ،؛.') if text!=original else original
    # These explicitly crafted German descriptions have already been checked and should remain intact.
    skip=set(GERMAN_SEARCH_SNIPPETS)
    rows=[];changed=0
    for url_node in ET.parse(output/'sitemap.xml').iter(ns+'loc'):
        url=url_node.text or ''; route=urlsplit(url).path; slug=route.strip('/')
        if not slug or not url.startswith(host+'/'):continue
        page=output/slug/'index.html'
        if not page.is_file():continue
        doc=page.read_text(encoding='utf-8');boundary=doc.find('</head>')
        if boundary<0:boundary=doc.find('<div class="app"')
        if boundary<0:continue
        head,body=doc[:boundary],doc[boundary:]
        if f'<link rel="canonical" href="{url}">' not in head:continue
        products=[]
        for raw in ld.findall(head):
            try:value=json.loads(raw)
            except (ValueError,TypeError):continue
            if isinstance(value,dict) and value.get('@type') in ('Product','ProductGroup') and value.get('url')==url:products.append(value)
        if len(products)!=1:continue
        product=products[0];name=clean(product.get('name',''));m=meta.search(head)
        if not name or not m or not m[2]:continue
        # Look only at the page's actual product section, not any shared hidden product panels.
        screen=re.search(r'<html\b[^>]*\bdata-screen="([^"]+)"',head);key=screen[1] if screen else slug
        own=re.search(r'<section\b[^>]*\bid="'+re.escape(key)+r'"[^>]*>.*?</section>',body,re.S)
        if not own:continue
        # The legacy URL contains "drain", but this exact SKU is a sealed access cover.
        # Keep the owner's distinction from the 15 cm and linear drains in search metadata only.
        if slug == 'hidden-floor-drain-20cm' and product.get('sku') == slug and name == 'غطاء ريكار أرضي مخفي 20 سم':
            snippet = 'غطاء ريجار بلاطة أرضي مخفي 20×20 سم قابل للتبليط، مع جوان إحكام يساعد على منع الروائح. غطاء للفتحة الأرضية وليس مصفاة لتصريف المياه. التشطيبات: كروم، ذهبي، أسود.'
            if unescape(m[2]) != snippet:
                page.write_text(head[:m.start(2)]+escape(snippet,quote=True)+head[m.end(2):]+body,encoding='utf-8');changed+=1
                status='updated'
            else:status='kept'
            rows.append((url,name,'غطاء ريجار بلاطة','',[x[0] for x in get_colors(product)],get_size(product),status))
            continue
        ad,country=actual_origin(product,own[0]);old=clean(m[2]);alias=alias_for(slug,name,old)
        colors=get_colors(product);sizes=get_size(product)
        if slug in skip:
            rows.append((url,name,alias,ad,[x[0] for x in colors],sizes,'existing-target'));continue
        new=remove_other_origin(old,country)
        have_origin=any(w in norm(new) for w in ((norm('ألماني'),norm('ألمانيا')) if ad=='ألماني' else (norm('إيطالي'),norm('إيطاليا')))) if ad else True
        missing_alias=bool(alias and norm(alias) not in norm(new))
        # Keep the existing unique model description intact. If it does not
        # identify its model at all, put the existing product name first. Add
        # just one locally used synonym, not a list of misspellings.
        model=clean(product.get('model',''))
        # The final model word/code is enough to recognize ordinary short forms.
        model_token=norm(model).split()[-1] if model and norm(model).split() else ''
        name_missing=bool(name and norm(name) not in norm(new) and (model_token and model_token not in norm(new).split()))
        if not model_token and name and len(name)<75 and norm(name) not in norm(new):
            # Avoid inserting a generic type where the existing description already has it.
            # Only add a distinct alphanumeric model code/name present in structured product name.
            tokens=[v for v in re.findall(r'[A-Za-z0-9][A-Za-z0-9.-]+',name) if v.lower() not in ('chrome','black','gold','rose','gray','grey','white','basin','mixer','system','shower','tall')]
            name_missing=bool(tokens and not any(norm(t) in norm(new) for t in tokens))
            if not tokens:
                last=norm(name).split()[-1] if norm(name).split() else ''
                generic={'مغسلة','حمام','مجلي','مطبخ','توب','ميني','شك','دفن','جداري','جدارية','طويل','قصير','معلق','ارضى','ارضي','ارضية','مربع','مربعة','دائري','دائرية','ابيض','اسود','دهبي','ذهبي','رمادي','كروم','مطفي','ناعم','كبس','صابون','مناشف','محارم','فراشي','ريكار','ستيل','ذكي','سمارت','مزدوج','مفرد','ستانلس','فواكه','الزاوية','دبل','الحمام','المغسلة','المجلي','الشاور','بورسلان','غرانيت','جرانيت','ديكور'}
                if last not in generic and len(last)>3 and last not in norm(new).split():name_missing=True
        if missing_alias:
            phrase=alias
            if ad and not have_origin:phrase+=' '+ad+('ة' if female(alias) else '')
            new=phrase+'، '+new.lstrip(' ،؛')
        elif ad and not have_origin:
            new=new.rstrip(' .،؛')+'. صنع في '+('ألمانيا' if ad=='ألماني' else 'إيطاليا')+'.'
        if name_missing:new=name+'، '+new
        present=norm(new)
        missing_colors=[ar for ar,raw in colors if norm(ar) not in present and norm(raw) not in present]
        if missing_colors:
            label='التشطيب' if len(missing_colors)==1 else 'التشطيبات'
            new=new.rstrip(' .،؛')+'. '+label+': '+'، '.join(missing_colors)+'.'
        if sizes:
            dimnorm=lambda x:re.sub(r'\s+','',norm(x))
            absent=[v for v in sizes if dimnorm(v) not in dimnorm(new)]
            if absent:new=new.rstrip(' .،؛')+'. المقاس: '+' أو '.join(absent)+'.'
        if new and new!=old:
            head=head[:m.start(2)]+escape(new,quote=True)+head[m.end(2):]
            page.write_text(head+body,encoding='utf-8');changed+=1
            status='updated'
        else:status='kept'
        rows.append((url,name,alias,ad,[x[0] for x in colors],sizes,status))
    # Category snippets answer broad shopping queries; product pages retain
    # their distinct model-specific descriptions.
    hubs = {
        'mixers':'خلاطات حمام ومغاسل من متجر سعد بدمشق: حنفيات مغسلة توب وميني، خلاطات جدارية وشلال. قارن الموديلات والألوان والأسعار.',
        'basin-mixers':'خلاطات مغسلة حمام من متجر سعد في سوريا: اختَر حنفية مغسلة توب طويلة للجرن فوق الرخام أو خلاط ميني قصير للمغسلة المدمجة، وقارن الألوان والأسعار.',
        'basin-mixers/tall':'خلاطات مغسلة توب طويلة، حنفيات مغسلة مرتفعة تناسب الجرون فوق الرخام. شوف الموديلات والألوان والأسعار بمتجر سعد بدمشق.',
        'basin-mixers/short':'خلاطات مغسلة ميني قصيرة من متجر سعد؛ حنفيات للمغاسل المدمجة. قارن الموديلات والتشطيبات والأسعار في سوريا.',
        'kitchen-mixers':'خلاطات وحنفيات مجلى المطبخ من متجر سعد بدمشق: خلاط مجلى شكّ، جداري أو سحب. شوف صور الموديلات والألوان والأسعار، مع شحن داخل سوريا.',
        'kitchen-sinks':'مجالي مطبخ وأحواض مجلى بيانو وسمارت، ومجالي ستانلس صناعي 201 و304 بمقاسات وألوان متعددة. قارن الموديلات بمتجر سعد في سوريا.',
        'bathroom-accessories':'إكسسوارات وملحقات حمام من متجر سعد: علاقات وحوامل فوط، موزع صابون، حامل فراشي الأسنان وأطقم حمام من ست قطع. اختَر اللون والتنسيق.',
        'bathroom-fittings':'ملحقات الحمام: شطاف، محبس زاوية، مصافي وصفايات شاور، بارات دوش، صبابات مغاسل وتجهيزات خزان دفن. قارن الموديلات والألوان بمتجر سعد.',
        'smart-showers':'أنظمة دوش وسيستم شاور للحمام من متجر سعد في سوريا، منها موديلات ألمانية وإيطالية. اختر مفاتيح بيانو أو مقابض دوّارة وقارن الألوان والأسعار.',
        'concealed-shower-mixer':'خلاطات شاور دفن وأنظمة دش مخفية بواجهات تحكّم جدارية. قارن عدد المخارج والتشطيبات والمكوّنات والأسعار بمتجر سعد في دمشق.',
        'wall-toilets':'كراسي حمام معلّقة وتواليت جداري بخزان دفن. قارن الأشكال الدائرية والمربّعة والمقاسات والألوان والأسعار بمتجر سعد.',
        'stand-toilets':'كراسي تواليت أرضية للحمام، موديلات بيضاء وملوّنة وكراسي ذكية. قارن مقاس الكرسي والسعر والصورة بمتجر سعد في سوريا.',
        'washbasins':'مغاسل وأحواض حمام: مغسلة معلّقة أو أرضية، أجران ديكور فوق الرخام، ومغاسل مع خزانة. اختَر المقاس والتصميم واللون بمتجر سعد.',
        'decorative-vessel-basins':'أجران وأحواض مغاسل ديكور فوق الرخام، تصاميم دائرية وبيضاوية ومستطيلة، بلور ونقشات رخامية. قارن المقاس واللون بمتجر سعد.',
        'jacuzzis-bathtubs':'جاكوزي وحوض استحمام وبانيو، بكادوش وغرف شاور من متجر سعد بدمشق. قارن المقاسات والمواصفات والأسعار والشحن لكل سوريا.',
    }
    for slug,snippet in hubs.items():
        page=output/slug/'index.html'
        if not page.is_file():continue
        doc=page.read_text(encoding='utf-8');boundary=doc.find('</head>')
        if boundary<0:boundary=doc.find('<div class="app"')
        if boundary<0:continue
        head,body=doc[:boundary],doc[boundary:];url=host+'/'+slug+'/'
        if f'<link rel="canonical" href="{url}">' not in head:continue
        m=meta.search(head)
        if not m:continue
        if unescape(m[2])!=snippet:
            page.write_text(head[:m.start(2)]+escape(snippet,quote=True)+head[m.end(2):]+body,encoding='utf-8');changed+=1
        rows.append((url,slug,'category','',[],[],'category'))
    return changed,rows

_saad_search_count, _saad_search_rows = enrich_syrian_catalog_descriptions(output)
print(f"Refined {_saad_search_count} Syrian product and category descriptions across {len(_saad_search_rows)} canonical pages.")


# Reconcile the existing image sitemap after late gallery and ProductGroup updates.
from image_search_details import (HTML as IMAGE_HTML, ALT as IMAGE_ALT, attr as image_attr,
    asset_url as valid_image_asset, product_record as image_product_record,
    section as image_section, PageImages as StorePageImages)
from catalog_search_copy import FINISHES as IMAGE_FINISHES
from html import escape as image_escape, unescape as image_unescape
from urllib.parse import urlsplit as image_split, unquote as image_unquote

def enrich_verified_gallery_alts(output):
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    host = 'https://saad1910.com'
    normal = lambda s: ' '.join(s.casefold().split())
    changed_pages = changed_alts = 0
    for node in ET.parse(output/'sitemap.xml').iter(ns+'loc'):
        canonical = node.text or ''
        u = image_split(canonical)
        path = image_unquote(u.path)
        if f'{u.scheme}://{u.netloc}' != host or not path.endswith('/') or '..' in path.split('/') or u.query or u.fragment:
            continue
        f = output/path.lstrip('/')/'index.html'
        if not f.is_file():
            continue
        doc = f.read_text(encoding='utf-8')
        head = doc.split('</head>',1)[0]
        if f'<link rel="canonical" href="{canonical}">' not in head:
            continue
        product = image_product_record(head, canonical)
        h = IMAGE_HTML.search(doc)
        key = (image_attr(h[0],'data-java-model') or image_attr(h[0],'data-screen')) if h else ''
        bounds = image_section(doc,key) if key else None
        if not product or not bounds:
            continue
        start,end = bounds
        markup = doc[start:end]
        controls = {normal(image_attr(m[0],'data-color')) for m in re.finditer(r'<button\b[^>]*>',markup,re.I) if image_attr(m[0],'data-color')}
        if not controls:
            continue
        heading = re.search(r'<h1\b[^>]*>(.*?)</h1>',markup,re.S|re.I)
        generic = {normal(product['name'])}
        if heading:
            generic.add(normal(image_unescape(re.sub(r'<[^>]+>','',heading[1]))))
        generic.discard('')
        parser = StorePageImages(markup,key,None,None)
        replacements = []
        for pos,raw,attrs,parents,hidden in parser.images:
            if not any('product-gallery' in p.attrs.get('class','').split() for p in parents):
                continue
            button = next((p for p in reversed(parents) if p.tag=='button'),None)
            if not button:
                continue
            c = button.attrs.get('data-gallery-color','')
            full = valid_image_asset(button.attrs.get('data-gallery-src'),output)
            thumbnail = valid_image_asset(attrs.get('src'),output)
            if not c or normal(c) not in controls or not full or not thumbnail or 'no-photo' in full:
                continue
            old = (attrs.get('alt') or '').strip()
            if old and normal(old) not in generic:
                continue
            color = IMAGE_FINISHES.get(normal(c),c)
            name = old or product['name']
            if normal(color) in normal(name) or normal(c) in normal(name):
                continue
            label = name+' · '+color
            parts = [x.strip() for x in button.attrs.get('aria-label','').split(' · ')]
            if len(parts)>=3 and normal(parts[0]) in generic and normal(parts[1]) in {normal(c),normal(color)} and parts[2]:
                label+=' · '+' · '.join(parts[2:])
            new_alt='alt="'+image_escape(label,quote=True)+'"'
            if IMAGE_ALT.search(raw):
                new=IMAGE_ALT.sub(lambda _:new_alt,raw,count=1)
            else:
                offset=raw.rfind('/>') if raw.endswith('/>') else raw.rfind('>')
                new=raw[:offset]+' '+new_alt+raw[offset:]
            if new!=raw:
                replacements.append((pos,raw,new))
        for pos,raw,new in reversed(replacements):
            assert markup[pos:pos+len(raw)] == raw
            markup=markup[:pos]+new+markup[pos+len(raw):]
        if replacements:
            f.write_text(doc[:start]+markup+doc[end:],encoding='utf-8')
            changed_pages+=1
            changed_alts+=len(replacements)
    return changed_pages,changed_alts

late_image_pages,late_image_count=complete_image_sitemap(output)
late_photo_pages,late_photo_labels,late_extra,late_maps=improve_image_search(output)
verified_gallery_pages,verified_gallery_alts=enrich_verified_gallery_alts(output)
print(f'Final image SEO: {late_image_count+late_extra} new verified sitemap links; {late_photo_labels+verified_gallery_alts} ALT labels, {verified_gallery_pages} exact-color gallery pages.')

# Invisible GA4 storefront engagement instrumentation. Only the generated hashed
# catalog JS references change; all page bodies, product copy, prices and images
# remain the same. Never infer a purchase from the invoice or WhatsApp flow.
def install_saad_engagement_measurement(output):
    catalog_refs = {}
    pattern = re.compile(r'(?<=src=")/assets/storefront-catalog-[0-9a-f]{12}\.js(?=")')
    for page in output.rglob("*.html"):
        source = page.read_text(encoding="utf-8")
        for ref in set(pattern.findall(source)):
            catalog_refs.setdefault(ref, []).append(page)
    if not catalog_refs:
        raise ValueError("No current storefront catalog script found for measurement")
    helpers = r"""
// SAAD aggregate catalog measurement. No form values, message contents, invoice
// identifiers, personal data or raw search text are included in these events.
function saadMeasureEvent(name, params) {
  try {
    if (location.hostname !== 'saad1910.com' || !Array.isArray(window.dataLayer)) return;
    (function () { window.dataLayer.push(arguments); })('event', name, {...params,page_location:location.origin+location.pathname});
  } catch {} // Measurement must never interrupt a customer action.
}
function saadMeasureItem(id, finish, quantity) {
  const product = products[id];
  if (!product || !Number.isSafeInteger(quantity) || quantity <= 0) return null;
  const item = {item_id:id, item_name:product.name, quantity};
  if (typeof product.category === 'string') item.item_category = product.category;
  if (typeof finish === 'string' && (Object.hasOwn(product.prices || {}, finish) || Object.hasOwn(product.images || {}, finish) || finish === product.defaultColor)) {
    item.item_variant = finish;
    const price = unitPrice(product, finish);
    if (typeof price === 'number' && Number.isFinite(price) && price >= 0) item.price = price;
  }
  return item;
}
function saadMeasureItems(name, items) {
  try {
    items = items.filter(Boolean);
    if (!items.length) return;
    const params = {currency:'USD', items};
    if (items.every(i => typeof i.price === 'number')) {
      params.value = Math.round(items.reduce((sum,i) => sum + i.price * i.quantity,0)*100)/100;
    }
    saadMeasureEvent(name, params);
  } catch {}
}
function saadMeasureCart(name) {
  try {
    saadMeasureItems(name, cart.map(i => saadMeasureItem(itemProduct(i),i.color,i.qty)));
  } catch {}
}
function saadMeasureAdded(id,finish,quantity) {
  try { saadMeasureItems('add_to_cart',[saadMeasureItem(id,finish,quantity)]); } catch {}
}
function saadMeasureProductView() {
  try {
    const route = document.documentElement.dataset.screen;
    const id = Object.hasOwn(products, route) ? route :
      Object.keys(products).find(i => products[i].listPath === location.pathname);
    if (!id || !products[id] || !document.getElementById(id)?.querySelector('[data-add-cart]')) return;
    // The title and model ID are trusted catalog fields; no query parameters.
    const item = saadMeasureItem(id,null,1);
    saadMeasureItems('view_item',[item]);
  } catch {}
}
const saadMeasureSearchVocabulary = [
  'خلاط','خلاطات','حنفية','حنفيات','حنفيه','حنفيت','مغسلة','مغاسل','مغسله','تواليت','مرحاض','كرسي','مجلى','مجلي','مجالي','شاور','شوار','دش','دوش','سيستم','سستم','نظام','نظان','بانيو','حمام','مطبخ','حوض','احواض','جرن','دفن','جداري','مرتفع','طويل','توب','قصير','معلق','ارضي','افقي','كلاسيك','مودرن','فخم','ديكور','سمارت','ذكي','بيانو','صباب','مصفاية','مصفايه','مصفاة','مصافي','صفاية','شطاف','شطافة','شطافه','محبس','زاوية','زوايا','اكسسوار','اكسسوارات','ملحقات','مراة','مرايا','رف','صابون','موزع','تنشيف','جاكوزي','كابينة','غرفة','شاك','شك','سحب','بار','طاسة','سماعة','كفالة','سعر','اسعار','المانى','الماني','المانية','ايطالي','ايطالية','المانيا','ايطاليا','كروم','اسود','اسود','ابيض','ذهبي','ذهبية','روز','غولد','جولد','براش','مفرش','رمادي','نحاسي','برونزي','ساتان','لامع','مات','ستانلس','بيج','فضي','مخفي','خفيف','ضغط','مياه','ماء','سوريا','دمشق','سعر','قطعة','قطع','chrome','black','white','gold','rose','gray','grey','brushed','satin','nickel','bronze','matte','shower','basin','mixer','sink','kitchen','toilet','bathroom','piano','smart','milano','grohe','java','mix','saad','kron','cube','aura','nova','ferrari','morix','plaiting','304','201'
];
const saadMeasureSearchMap = new Map(saadMeasureSearchVocabulary.map(v=>[normalizeCatalogSearch(v),v]));
// Fixed, public catalog vocabulary only. Never copy a partial match or raw text.
for (const [alias, label] of [
  ['غروهي','grohe'],['غروه','grohe'],['كروهي','grohe'],['كروه','grohe'],['جروهي','grohe'],
  ['ميلانو','milano'],['كرون','kron'],['خزان','خزان'],['خزانات','خزانات'],['سواد','سواد'],['بياض','بياض'],
  ['ستانلس','ستانلس'],['ستينلس','ستانلس'],['ستالس','ستانلس'],
]) saadMeasureSearchMap.set(normalizeCatalogSearch(alias),label);
// These exact pairs are published kitchen-sink sizes. No standalone/free-form
// numbers, other category sizes, arbitrary measurements, or unknown pairs.
const saadMeasureSinkSizes = new Map([['60x45','60x45'],['70x50','70x50'],['75x45','75x45'],['80x50','80x50'],['85x50','85x50']]);
function saadMeasureSearchLabel(value) {
  const tokens = value.split(' ');
  const sink = tokens.some(t=>['مجلى','مجلي','مجالي','sink'].includes(t)) &&
    !tokens.some(t=>['خلاط','خلاطات','حنفية','حنفيات','حنفيه','حنفيت','mixer'].includes(t));
  if (tokens.length>8) return 'other_catalog_search';
  const labels=tokens.map(t=>saadMeasureSearchMap.get(t) ||
    (sink ? saadMeasureSinkSizes.get(t.replace('×','x')) : undefined));
  if (labels.every(Boolean)) return labels.join(' ');
  return Object.hasOwn(products,value) ? 'model:' + Object.keys(products).find(id=>id===value) : 'other_catalog_search';
}
let saadMeasureSearchTimer = null;
let saadMeasureLastSearch = null;
function saadMeasureSearchNow(value) {
  try {
    if (!value || normalizeCatalogSearch(query.value)!==value || value===saadMeasureLastSearch) return;
    // This is the actual rendered result count, not the vocabulary match.
    const count = result.querySelectorAll('a[data-search-product]').length;
    const label = saadMeasureSearchLabel(value);
    const term = count===0 ? 'no_results:'+label : label;
    saadMeasureLastSearch = value;
    saadMeasureEvent('view_search_results', {search_term:term, catalog_results:count});
  } catch {}
}
function saadMeasureSearch(event) {
  try {
    // Programmatic restoration of a previous search is not a new customer search.
    if (!event.isTrusted) return;
    clearTimeout(saadMeasureSearchTimer);
    const value=normalizeCatalogSearch(query.value);
    if (!value) { saadMeasureLastSearch=null; return; }
    saadMeasureSearchTimer=setTimeout(()=>saadMeasureSearchNow(value),900);
  } catch {}
}
function saadMeasureSearchClick(event) {
  try {
    // A genuine click on a rendered result can navigate before the debounce.
    // The same deduplication prevents a second event if the timer already fired.
    if (!event.isTrusted || !event.target?.closest || !result.contains(event.target.closest('a[data-search-product]'))) return;
    clearTimeout(saadMeasureSearchTimer);
    saadMeasureSearchNow(normalizeCatalogSearch(query.value));
  } catch {}
}
"""
    replacements = [
        ('  if (screen.querySelector("[data-clearance-finishes]")) {\n    choices.find(choice => choice.dataset.color === requestedFinish)?.click();', '  // Existing ProductGroup deep links preselect only an exact declared finish.\n  if (id === initialProductId && initialProductData?.[\'@type\'] === \'ProductGroup\'\n      && requestedFinish && location.pathname === new URL(initialProductData.url, location.origin).pathname\n      && initialProductData.hasVariant?.some(v => {\n        if (typeof v.url !== \'string\') return false;\n        const variantUrl = new URL(v.url, location.origin);\n        return variantUrl.origin === location.origin && variantUrl.pathname === location.pathname\n          && variantUrl.searchParams.get(\'color\') === requestedFinish;\n      }) && Object.hasOwn(product.images || {}, requestedFinish)) {\n    choices.find(choice => choice.dataset.color === requestedFinish)?.click();\n  }\n  if (screen.querySelector("[data-clearance-finishes]")) {\n    choices.find(choice => choice.dataset.color === requestedFinish)?.click();'),
        ('query.addEventListener("input", renderCatalogSearch);',
         'query.addEventListener("input", renderCatalogSearch);\nquery.addEventListener("input", saadMeasureSearch);\nresult.addEventListener("click", saadMeasureSearchClick, true);'),
        ('invoiceRequest = {version, id: crypto.randomUUID()};',
         'invoiceRequest = {version, id: crypto.randomUUID()};\n    saadMeasureCart("begin_checkout");'),
        ('state.whatsAppUrl = invoiceWhatsAppUrl(preparedInvoice,url);',
         'state.whatsAppUrl = invoiceWhatsAppUrl(preparedInvoice,url);\n    if (!state.saadMeasuredReady) {\n      state.saadMeasuredReady = true;\n      saadMeasureCart("saad_invoice_ready");\n    }'),
        ('window.open(draftUrl,"_blank","noopener,noreferrer");',
         'if (!invoiceLinkState.saadMeasuredHandoff) {\n    invoiceLinkState.saadMeasuredHandoff = true;\n    saadMeasureCart("saad_whatsapp_order_handoff");\n  }\n  window.open(draftUrl,"_blank","noopener,noreferrer");'),
        ('return {product: products[id], color, quantity: existing.qty, alreadyPresent: previous === existing.qty};',
         'if (existing.qty > previous) saadMeasureAdded(id,color,existing.qty-previous);\n      return {product: products[id], color, quantity: existing.qty, alreadyPresent: previous === existing.qty};'),
        ('return {product: products[id], color, quantity, alreadyPresent: false};',
         'saadMeasureAdded(id,color,quantity);\n    return {product: products[id], color, quantity, alreadyPresent: false};'),
        ('else cart.push({product: vesselCartIds[id] ?? id, color, qty: quantity});\n  persistCart();\n  renderCart();',
         'else cart.push({product: vesselCartIds[id] ?? id, color, qty: quantity});\n  persistCart();\n  renderCart();\n  saadMeasureAdded(id,color,quantity);'),
    ]
    changed_pages = set()
    for ref, pages in catalog_refs.items():
        current = (output / ref.lstrip("/")).read_text(encoding="utf-8")
        if "function saadMeasureEvent(" in current:
            raise ValueError("Catalog engagement instrumentation already applied")
        for before, after in replacements:
            if current.count(before) != 1:
                raise ValueError(f"Storefront measurement hook drift: {before[:80]}")
            current = current.replace(before, after, 1)
        # Helpers must initialize before an initial render/register operation.
        # The catalog begins with static function declarations, but a top-level
        # vocabulary initializer would depend on normalizeCatalogSearch being defined
        # as a function declaration (hoisted). Flag this carefully if source changes.
        current = helpers + "\n" + current
        current += "\nif (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',saadMeasureProductView,{once:true}); else setTimeout(saadMeasureProductView,0);\n"
        new_ref = asset(output, "storefront-catalog.js", current.encode("utf-8"))
        if new_ref == ref:
            raise ValueError("Expected new content-hashed catalog JS")
        for page in pages:
            html = page.read_text(encoding="utf-8")
            old = f'src="{ref}"'
            if old not in html:
                raise ValueError("Catalog reference drift")
            page.write_text(html.replace(old, f'src="{new_ref}"'),encoding="utf-8")
            changed_pages.add(page)
    return len(changed_pages)

# Deduplicate the canonical product JSON-LD used by the catalog runtime, and
# expose verified simple finish-specific offers without changing visible content.
def verified_group_availability(group, url, key, entry, section, java_editions, stock_map, stock_key):
    """Populate missing stock metadata only for exact, purchasable catalog variants."""
    import re
    from html import unescape
    from urllib.parse import urlsplit, parse_qs

    if group.get('@type') != 'ProductGroup' or group.get('url') != url:
        return 0
    variants=group.get('hasVariant')
    if not isinstance(variants,list) or len(variants)<2:
        return 0
    base='https://saad1910.com'
    if entry.get('path') != urlsplit(url).path:
        return 0
    prices, images=entry.get('prices',{}), entry.get('images',{})
    if not prices or set(prices)!=set(images):
        return 0
    if any(a in section for a in ('data-steel-grade','data-reservoir','data-family-summary','data-internal-bidet','data-arm-mount')):
        return 0
    buttons=re.findall(r'<button\b[^>]*\bdata-add-cart\b[^>]*>',section)
    if len(buttons)!=1:
        return 0
    blocked=stock_map.get(key,())
    fully_sold_out=blocked is None
    if bool(re.search(r'\bdisabled\b', buttons[0])) != fully_sold_out:
        return 0
    if fully_sold_out and 'data-stock-unavailable' not in buttons[0]:
        return 0
    blocked_keys={stock_key(v) for v in blocked or ()}
    editions=[e for e in java_editions.values() if key in e.get('ids',[])]
    if len(editions)>1:
        return 0
    if editions:
        # The shipped Java controller translates its URL slugs to catalog finishes.
        mapping=editions[0].get('finishes',{})
        if not isinstance(mapping,dict) or set(mapping.values())!=set(prices):
            return 0
    else:
        if 'data-mixer-finish' in section:
            return 0
        choices=set(map(unescape,re.findall(r'<button\b[^>]*\bdata-color="([^"]+)"',section,re.S)))
        if choices!=set(prices):
            return 0
        if 'data-clearance' in section and not entry.get('final'):
            return 0
        mapping={c:c for c in choices}
    todo=[];seen=set()
    for variant in variants:
        if not isinstance(variant,dict) or variant.get('@type')!='Product':
            return 0
        offer=variant.get('offers')
        if not isinstance(offer,dict) or offer.get('@type')!='Offer':
            return 0
        link=offer.get('url')
        if not isinstance(link,str) or variant.get('url',link)!=link:
            return 0
        split=urlsplit(link);query=parse_qs(split.query,keep_blank_values=True)
        if split.scheme!='https' or split.netloc!='saad1910.com' or split.path!=entry['path'] or split.fragment or set(query)!={'color'} or len(query['color'])!=1:
            return 0
        color=mapping.get(query['color'][0])
        if color not in prices or color in seen:
            return 0
        seen.add(color)
        pic=variant.get('image')
        if isinstance(pic,list) and len(pic)==1: pic=pic[0]
        if (pic != base+images[color] or offer.get('price')!=prices[color]
                or offer.get('priceCurrency')!='USD' or not isinstance(prices[color],(int,float))
                or prices[color]<=0):
            return 0
        expected='https://schema.org/'+('OutOfStock' if fully_sold_out or stock_key(color) in blocked_keys else 'InStock')
        if 'availability' in offer:
            if offer['availability']!=expected:
                return 0
        else:
            todo.append((offer,expected))
    if seen!=set(prices):
        return 0
    for offer,expected in todo:
        offer['availability']=expected
    return len(todo)

def finalize_verified_product_schema(output):
    import subprocess
    from html import unescape
    from urllib.parse import urlsplit, urlencode
    from stock_availability import OUT_OF_STOCK, stock_key
    base='https://saad1910.com'
    catalog_pattern=re.compile(r'(?<=src=")/assets/storefront-catalog-[a-f0-9]+\.js(?=")')
    catalog_ref,=set(catalog_pattern.findall((output/'index.html').read_text(encoding='utf-8')))
    records=json.loads(subprocess.check_output(['node',str(package/'private-invitation'/'catalog.cjs'),str(output/catalog_ref.lstrip('/')),'--include-path'],encoding='utf-8'))
    targets={'pelle','seven','dragon','lunaire-digital-blus-concealed-basin','tissue-holder','wall-towel-rack','cabinet-golf','shower-mcpoloo','piano-five-function-304'}
    ld=re.compile(r'(<script\b[^>]*\btype="application/ld\+json"[^>]*>)(.*?)(</script>)',re.S)
    # Resolve Java finish aliases from the same shipped catalog controller.
    catalog_source=(output/catalog_ref.lstrip('/')).read_text(encoding='utf-8')
    java_editions={}
    try:
        java_editions=json.loads(re.search(r'const javaEditions = (\{[^\n]+\});',catalog_source)[1])
        java_editions['__base__']={
            'ids':json.loads(re.search(r'const javaMixModelIds = new Set\(currentEdition\?\.ids \?\?\s*(\[[^\n]+\])\);',catalog_source)[1]),
            'finishes':json.loads(re.search(r'const javaMixFinishes = (\{[^\n]+\});',catalog_source)[1])
        }
    except (TypeError,ValueError,KeyError):
        # If the Java mapping changes, those unmatched offers remain untouched.
        java_editions={}
    id_count=group_count=variant_count=availability_count=0
    for n in ET.parse(output/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
        url=n.text or ''; slug=urlsplit(url).path.strip('/')
        if not slug or not url.startswith(base+'/'): continue
        page=output/slug/'index.html'
        if not page.is_file(): continue
        doc=page.read_text(encoding='utf-8'); boundary=doc.find('</head>')
        if boundary<0: boundary=doc.find('<div class="app"')
        if boundary<0: continue
        head,body=doc[:boundary],doc[boundary:]
        if f'<link rel="canonical" href="{url}">' not in head or not catalog_pattern.search(doc): continue
        active=re.search(r'<html\b[^>]*\bdata-java-model="([^"]+)"',head) or re.search(r'<html\b[^>]*\bdata-screen="([^"]+)"',head)
        if not active or active[1] not in records: continue
        key=active[1]; entry=records[key]
        section=re.search(r'<section\b[^>]*\bid="'+re.escape(key)+r'"[^>]*>(.*?)</section>',body,re.S)
        if not section or 'data-add-cart' not in section[1]: continue
        matches=[]
        for m in ld.finditer(head):
            try: value=json.loads(m[2])
            except (TypeError,ValueError): continue
            if isinstance(value,dict) and value.get('@type') in ('Product','ProductGroup') and value.get('url')==url: matches.append((m,value))
        if len(matches)!=1: continue
        m,product=matches[0]; tag=m[1]; data=m[2]
        if 'id="store-product-schema"' not in tag:
            if re.search(r'\bid\s*=',tag) or re.search(r'\bid="store-product-schema"',doc): continue
            tag=tag.replace('<script','<script id="store-product-schema"',1); id_count+=1
        if slug in targets and key==slug and product.get('@type')=='Product':
            prices,images=entry['prices'],entry['images']
            choices=set(map(unescape,re.findall(r'<button\b[^>]*\bdata-color="([^"]+)"',section[1],re.S)))
            extra=any(a in section[1] for a in ('data-steel-grade','data-reservoir','data-family-summary','data-internal-bidet','data-arm-mount','data-mixer-finish','data-clearance'))
            if len(choices)>1 and choices==set(prices)==set(images) and not extra and all(re.fullmatch(r'/assets/[\w.-]+\.(?:webp|jpe?g|png)',images[c],re.I|re.ASCII) and (output/images[c].lstrip('/')).is_file() and not re.search(r'no-photo|placeholder',images[c],re.I) for c in choices):
                original_offers=product.get('offers')
                if isinstance(original_offers,list): old={str(o.get('name')):o for o in original_offers if isinstance(o,dict)}
                elif isinstance(original_offers,dict) and original_offers.get('@type')=='Offer': old={c:original_offers for c in choices}
                else: old={}
                if set(old)==choices and all(float(old[c].get('price',-1))==prices[c] for c in choices):
                    group={k:v for k,v in product.items() if k not in ('@type','sku','offers','color')}; group.update({'@type':'ProductGroup','productGroupID':slug,'variesBy':['https://schema.org/color'],'hasVariant':[]})
                    for color in prices:
                        variant_url=url+'?'+urlencode({'color':color}); sku=slug+'-'+re.sub('[^a-z0-9]+','-',color.casefold()).strip('-')
                        offer={k:v for k,v in old[color].items() if k not in ('name','url','price','priceCurrency')}
                        offer.update({'@type':'Offer','url':variant_url,'price':prices[color],'priceCurrency':'USD'})
                        if key in OUT_OF_STOCK:
                            blocked=OUT_OF_STOCK[key]; unavailable=blocked is None or stock_key(color) in {stock_key(v) for v in blocked}
                            offer['availability']='https://schema.org/'+('OutOfStock' if unavailable else 'InStock')
                        variant={'@type':'Product','@id':variant_url+'#product','url':variant_url,'sku':sku,'name':product['name']+' · '+color,'color':color,'image':base+images[color],'offers':offer}
                        if product.get('description'): variant['description']=product['description']
                        group['hasVariant'].append(variant)
                    data=json.dumps(group,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'); group_count+=1; variant_count+=len(group['hasVariant'])
        final_group=json.loads(data)
        added=verified_group_availability(final_group,url,key,entry,section[1],java_editions,OUT_OF_STOCK,stock_key)
        if added:
            data=json.dumps(final_group,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
            availability_count+=added
        if tag!=m[1] or data!=m[2]:
            page.write_text(head[:m.start()]+tag+data+m[3]+head[m.end():]+body,encoding='utf-8')
    return id_count,group_count,variant_count,availability_count

print('Final verified Product schema:',finalize_verified_product_schema(output))

print(f"Installed catalog engagement telemetry on {install_saad_engagement_measurement(output)} pages (no purchase events).")

# Make the existing public policy more discoverable without changing any terms.
_policy_page = output/'store-policy'/'index.html'
_policy_doc = _policy_page.read_text(encoding='utf-8')
_policy_old = '<meta name="description" content="تعرّفوا على سياسة متجر SAAD للشحن والدفع والاسترجاع والاستبدال والكفالة وخصوصية الطلب.">'
_policy_new = '<meta name="description" content="كفالة سعد للمنتجات المشمولة: 5 سنوات، سنتان استبدال وثلاث سنوات صيانة. تفاصيل الشحن والدفع والاسترجاع والاستبدال في متجر سعد للأدوات الصحية بسوريا.">'
if _policy_old in _policy_doc and 'الاستبدال خلال أول سنتين، والصيانة خلال السنوات الثلاث التالية' in _policy_doc:
    _policy_page.write_text(_policy_doc.replace(_policy_old,_policy_new,1), encoding='utf-8')

# Publish two stand-alone, useful buyer guides, without editing existing pages.
def publish_practical_buyer_guides(output):
    from html import escape, unescape
    from urllib.parse import urlsplit
    base = "https://saad1910.com"
    sitemap = output / "sitemap.xml"
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    raw = sitemap.read_text(encoding="utf-8")
    existing = {n.text for n in ET.fromstring(raw).iter(ns + "loc")}
    template = (output / "bathroom-fixtures-damascus/index.html").read_text(encoding="utf-8")
    styles = [c for c in re.findall(r"<style\b[^>]*>(.*?)</style>", template, re.S)
              if "--bg:#171512" in c and ".grid" in c and ".cardbody" in c]
    if len(styles) != 1:
        raise ValueError("Existing guide style changed")
    style = styles[0] + ".guide-list{max-width:49rem;color:var(--muted);padding-inline-start:1.6rem}.guide-list li{margin-block:.65rem}.guide-list strong{color:var(--ink)}"
    analytics = re.search(r'<script defer src="/assets/store-analytics-[a-f0-9]+\.js" data-measurement-id="[^"]+"></script>', template)
    header = '<header><div class="wrap bar"><a class="brand" href="/"><img width="40" height="40" src="/assets/saad-gold-mark.webp" alt="" decoding="async">شركة سعد شيخ الحدادين</a><a href="/collections/" aria-label="العودة للمجموعات">رجوع</a></div></header>'
    footer = '<footer><div class="wrap"><a href="/branches/">عناوين الفروع وأرقام التواصل</a> · <a href="/store-policy/">سياسة المتجر والكفالة</a> · <a href="/">العودة إلى متجر سعد</a></div></footer>'
    warranty = '<div class="more"><h2>الكفالة والتوصيل</h2><p>كفالة سعد الذهبية على المنتجات المشمولة لمدة 5 سنوات: سنتان للاستبدال، ثم ثلاث سنوات للصيانة. نوصل الطلبات إلى جميع المحافظات السورية مجاناً وفق <a href="/store-policy/">سياسة متجر سعد</a>، التي توضّح شروط الكفالة والاستبدال والدفع. يمكنك معاينة الموديلات في فرع المناخلية بدمشق أو فرع عين ترما بريف دمشق؛ <a href="/branches/">العناوين والتواصل</a>.</p></div>'
    guides = {
      "how-to-choose-shower": {
        "title":"كيف تختار سيستم شاور مناسب لضغط المياه؟",
        "description":"دليل اختيار نظام الدوش في سوريا: ضغط المياه، سيستم شاور بمقابض دوارة أو بيانو، مخارج المياه، الدفن أو التركيب الظاهر، وكفالة سعد.",
        "intro":"اختيار الشاور مو بس قصة لون أو شكل. الأهم إن نظام الدوش ينسجم مع ضغط المياه والتمديدات الموجودة بالبيت. هاد الدليل بيساعدك تختار قبل ما تشتري أو تبلّش بإكساء الحمّام.",
        "sections":[
          ("إذا ضخ المياه ضعيف، شو لازم تعرف؟",
           """<p>قبل اختيار شاور بيانو أو شاور ذكي، اطلب من الفني قياس الضغط وتدفق المياه عند نقطة التركيب أثناء التشغيل، وليس فقط عند الخزان أو المضخة. قارن النتيجة بمتطلبات الموديل المحدد.</p><p>إذا بتفضل مقابض دوارة بدل مفاتيح البيانو، فيك تختار نظاماً ميكانيكياً مثل KRON. المقبض الدوار لحاله لا يرفع ضغط المياه؛ أداء أي شاور بيتعلق بالتغذية الفعلية ومتطلبات الجهاز. وإذا كان الشاور فيه شاشة أو إضاءة بتعتمد على حركة المياه، لازم تتأكد من الحد الأدنى اللازم لتشغيلها.</p>"""),
          ("ظاهر ولا دفن؟ وكم مخرج مياه؟",
           """<ul class="guide-list"><li><strong>النظام الظاهر:</strong> تأكد من مكان مخارج الماء الحار والبارد، وموقع المصب، والمساحة المتاحة للطاسة والسماعة.</li><li><strong>نظام الدفن:</strong> اختَر جسم الخلاط والواجهة المتوافقين قبل إغلاق الحائط، وحدد عدد المخارج المطلوبة. إذا عندك جسم دفن قديم، ابعت صورة وموديله قبل اختيار واجهة بديلة.</li><li><strong>المخارج:</strong> الطاسة العلوية والسماعة اليدوية والمصب السفلي احتياجات مختلفة؛ عدد المخارج لا يعني بالضرورة أنها تعمل معاً في الوقت نفسه. تحقق من طريقة التحويل بالموديل.</li></ul><p>شوف <a href="/concealed-shower-mixer/">خلاطات الشاور الدفن</a> إذا كنت لسا بمرحلة التمديدات.</p>"""),
          ("شو المعلومات اللي لازم تجهزها قبل الطلب؟",
           """<ol class="guide-list"><li>صورة التمديدات الحالية والمساحة والارتفاع المتاح.</li><li>نتيجة قياس ضغط وتدفق المياه من الفني.</li><li>عدد المخارج وطريقة التحكم المرغوبة: مقبض دوار أو مفاتيح بيانو.</li><li>لون القطع الثانية بالحمّام، لحتى تختار تشطيب متناسق: كروم، روز غولد، ذهبي، أسود أو رمادي بحسب خيارات الموديل.</li></ol>"""),
        ],
        "examples":[("shower-kron","سيستم شاور كرون","KRON","مقابض دوارة وثلاثة مخارج؛ روز غولد، ذهبي ورمادي"),("shower-midas","شاور بيانو ميداس","MIDAS","خيار للمقارنة إذا بتفضل مفاتيح البيانو")],
        "example_title":"قارن بين أسلوبي التحكم",
        "related":[("/smart-showers/","كل الشاورات الذكية"),("/concealed-sets/","أطقم الدفن"),("/bathroom-fixtures-damascus/","دليل تجهيز الحمّام"),("/how-to-choose-kitchen-sink/","دليل اختيار مجلى المطبخ")],
      },
      "how-to-choose-kitchen-sink": {
        "title":"كيف تختار مجلى المطبخ: المقاس والستانلس والبيانو",
        "description":"دليل شراء أحواض المجلى في سوريا: مواصفات ستانلس 201 و304، مقاس المجلى، حوض صناعي أو بيانو، وملحقاته مع كفالة سعد.",
        "intro":"قبل شراء مجلى مطبخ جديد، قارن أربع شغلات: مقاس فتحة الرخامة، نوع الستانلس ستيل، طريقة الاستخدام، والتمديدات. هيك بتعرف إذا الأنسب حوض صناعي بسيط أو مجلى بيانو مزود بوظائف إضافية.",
        "sections":[
          ("أول خطوة: قِس الفتحة مو بس المجلى",
           """<ul class="guide-list"><li>قِس المساحة الخارجية المتاحة على الرخامة وعرض الخزانة من الداخل، وانتبه لمكان الأنبوب والسيفون.</li><li>لا تعتمد على مقاس الحوض الخارجي وحده عند القص؛ لازم تتأكد من قالب فتحة التركيب الخاص بالموديل وطريقة تثبيته.</li><li>إذا بتغسل أواني كبيرة، قارن عمق الحوض ومساحة الحركة ومكان المصب. وإذا فيك تركب رف أو سلة، تأكد من المقاس والتوافق.</li></ul>"""),
          ("ستانلس 201 أو 304؟",
           """<p>الرقم المكتوب على مواصفات الستانلس هو درجة السبيكة، مو مقياس لحجم الحوض أو سماكته. متجر سعد يعرض موديلات بدرجتي 201 و304 بحسب المنتج. ما فيك تحدد الدرجة من اللمعة أو اللون وحده؛ لازم تكون مذكورة بمواصفات القطعة.</p><p>قارن الدرجة المعلنة والسماكة والتشطيب وتعليمات التنظيف لكل نموذج، مو سعره وحده. ولا تعتبر أي نوع من الستانلس حصانة مطلقة ضد التأثر بالمواد الكيميائية أو سوء الاستخدام.</p>"""),
          ("مجلى صناعي أو بيانو؟",
           """<p>إذا أولويتك حوض واسع وطريقة استخدام بسيطة، قارن أحواض المجلى الصناعية. أما إذا بتحتاج وظائف متعددة، شوف موديلات البيانو وعدد المفاتيح والمخارج والملحقات الموجودة فعلاً. مثلاً، مجلى البيانو 304 بخمسة مفاتيح بمقاس 80 × 50 سم يوفّر شلالين بحسب صفحة الموديل.</p><p>لاختيارات البيانو المزودة بشاشة أو إضاءة، تأكد من متطلبات التشغيل وضغط المياه قبل الشراء. ولأي مجلى، راجع مساحة فتح المقبض وخلفية الرخامة وتوافق خلاط المطبخ مع فتحة التركيب.</p>"""),
          ("قائمة قبل الطلب",
           """<ol class="guide-list"><li>المقاس الخارجي المطلوب وقياسات فتحة الرخامة والخزانة.</li><li>درجة الستانلس المطلوبة، 201 أو 304، بحسب مواصفات الموديل.</li><li>هل بدك حوضاً بسيطاً أو بيانو؟ حدّد الوظائف اللي رح تستخدمها.</li><li>اختَر التشطيب واللون من الخيارات المعروضة، وتأكد من الملحقات المرفقة أو المطلوبة بشكل منفصل.</li></ol>"""),
        ],
        "examples":[("industrial-stainless-steel-sink-80x50","مجلى صناعي","80 × 50","قارن الدرجة والتشطيب المناسبين بمواصفات الموديل"),("piano-five-function-304","مجلى بيانو بخمسة مفاتيح","304 · 80 × 50","خمسة مفاتيح وشلالان"),("smart-seven-key-sink-304","مجلى سمارت بسبعة مفاتيح","304","قارن طريقة التحكم والملحقات")],
        "example_title":"أمثلة للمقارنة من متجر سعد",
        "related":[("/kitchen-sinks/","كل أحواض المجلى"),("/kitchen-mixers/","خلاطات المطبخ"),("/kitchen-accessories/","إكسسوارات المجلى"),("/kitchen-mixers-damascus/","دليل اختيار خلاط المطبخ"),("/how-to-choose-shower/","دليل اختيار نظام الدوش")],
      },
      "how-to-choose-granite-basin": {
        "title":"كيف تختار مغسلة غرانيت للحمام: المقاس والإضاءة والحوضين",
        "description":"دليل مغاسل الغرانيت والجرانيت في دمشق وسوريا: اختَر مقاس 60 أو 80 سم، مغسلة مزدوجة 120 سم، أو مغسلة مضاءة أو للوضوء. أمثلة من متجر سعد.",
        "intro":"لحمّام صغير أو حمّام عائلي، اختيار مغسلة الغرانيت (الجرانيت) بيبدأ من المساحة وطريقة الاستخدام، مو النقشة وحدها. قارن المقاس والحوض والإضاءة والملحقات قبل ما تحدد الموديل.",
        "sections":[
          ("مغسلة مفردة أم مغسلة بحوضين؟",
           """<p>المغاسل الكلاسيكية بهالمجموعة تُعرض بمقاسي 60 × 50 و80 × 50 سم، وفي منها 120 × 50 سم بحوضين. قِس العرض والعمق المتاحين، واترك مجال لحركة الباب والوقوف أمام المغسلة. إذا بدك حوضين، راجع نقاط تغذية المياه والصرف وتوزيع الخلاطات مع الفني قبل تثبيت المغسلة.</p><p>المقاس الأصغر مناسب للمقارنة عند ضيق المساحة؛ الحوضان خيار للعائلة إذا كانت المساحة والتمديدات تسمح. المقاسات المذكورة أمثلة من <a href="/granite-basins/">مجموعة مغاسل الغرانيت</a> وليست مقاساً موحّداً لكل موديل.</p>"""),
          ("الإضاءة بالمراية أو بواجهة المغسلة؟",
           """<p>بعض التصاميم الكلاسيكية مثل الأسود المرخّم بالرمادي معها رف ديكور ومراية بإضاءة محيطية بثلاث درجات لونية تتبدّل باللمس. أما ترافنتينو المضاءة، ففيها إضاءة مدمجة بواجهة المغسلة أيضاً. قارن الصور والمواصفات لتعرف وين الإضاءة وشو الملحقات اللي بتجي مع الموديل.</p><p>قبل التركيب بغرفة رطبة، خلّي فني كهرباء يتأكد من مكان التغذية والحماية المناسبة لمواصفات الجهاز. لا تفترض أن جميع المغاسل المضيئة لها متطلبات توصيل واحدة.</p>"""),
          ("مغسلة للوضوء وغسل القدمين",
           """<p>إذا المطلوب مغسلة للوضوء، في موديل بمقاس 60 × 50 سم يجمع حوضاً علوياً وحيّزاً سفلياً لغسل القدمين، ومعه الخلاط والملحقات حسب مواصفاته. اتأكد من سهولة الوصول للحوض السفلي وتوافق نقاط المياه والصرف مع الفني.</p>"""),
          ("قائمة قبل الشراء والتركيب",
           """<ol class="guide-list"><li>قِس العرض والعمق والمساحة المتاحة حول المغسلة.</li><li>حدّد حوضاً مفرداً أو مزدوجاً، أو مغسلة مخصصة للوضوء.</li><li>راجع موقع التغذية والصرف ونقاط تثبيت المغسلة مع الفني، وأرسل صورة للتمديدات إذا كانت موجودة مسبقاً.</li><li>قارن النقشة والرف والمراية والإضاءة وما يشمله الموديل من ملحقات؛ راجع السعر والتوفر مباشرة من بطاقة المنتج.</li></ol>"""),
        ],
        "examples":[("granite-black-gray-60x50","مغسلة غرانيت كلاسيكية","60 / 80 / 120 cm","أسود مرخّم رمادي؛ 120 سم بحوضين"),("granite-travertino-illuminated","مغسلة غرانيت ترافنتينو مضاءة","60 / 80 cm","إضاءة مدمجة بالواجهة، رف ومراية"),("granite-white-gray-wudu","مغسلة غرانيت للوضوء","60 × 50 cm","حوض علوي وحيّز لغسل القدمين")],
        "example_title":"ثلاثة تصاميم للمقارنة من متجر سعد",
        "related":[("/granite-basins/","كل مغاسل الغرانيت"),("/washbasins/","المغاسل والخزائن"),("/bathroom-fixtures-damascus/","دليل تجهيز الحمّام"),("/how-to-choose-shower/","دليل اختيار نظام الدوش")],
      },
    }
    urls = {base + "/" + slug + "/" for slug in guides}
    if existing & urls or any((output / slug).exists() for slug in guides):
        raise ValueError("Buyer guide path collision")
    if raw.count("</urlset>") != 1:
        raise ValueError("Unexpected sitemap root markup")

    def require_link(url):
        if not url.startswith("/") or url.startswith("//") or urlsplit(url).query:
            raise ValueError(f"Nonlocal buyer-guide link: {url}")
        if not (output / url.lstrip("/") / "index.html").is_file() and base + url not in urls:
            raise ValueError(f"Missing buyer-guide destination: {url}")

    def card(product, label, model, detail):
        path = "/" + product + "/"
        require_link(path)
        doc = (output / product / "index.html").read_text(encoding="utf-8")
        if f'<link rel="canonical" href="{base}{path}">' not in doc:
            raise ValueError(f"Buyer-guide example not canonical: {path}")
        image = re.search(r'<meta property="og:image" content="([^"]+)">', doc)
        if not image:
            raise ValueError(f"Missing example photo: {path}")
        photo = unescape(image[1])
        parsed = urlsplit(photo)
        if parsed.scheme != "https" or parsed.netloc != "saad1910.com" or not parsed.path.startswith("/assets/") or parsed.query or parsed.fragment or not (output / parsed.path.lstrip("/")).is_file():
            raise ValueError(f"Buyer-guide example photo absent or not local: {path}")
        return (f'<a class="card" href="{path}"><img width="400" height="500" src="{escape(parsed.path,quote=True)}" '
                f'alt="{escape(label+" "+model,quote=True)}" decoding="async" loading="lazy">'
                f'<div class="cardbody"><h3>{escape(label)}</h3><span class="model"><bdi>{escape(model)}</bdi></span>'
                f'<span>{escape(detail)}</span></div></a>')

    pages = {}
    for slug, g in guides.items():
        url = f"{base}/{slug}/"
        full_title = g["title"] + " | شركة سعد شيخ الحدادين"
        data = {"@context":"https://schema.org","@type":"WebPage","url":url,"name":g["title"],
                "description":g["description"],"inLanguage":"ar-SY",
                "publisher":{"@type":"Organization","name":"شركة سعد شيخ الحدادين","url":base+"/"}}
        schema = json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
        sections = "".join(f'<div class="group"><h2>{escape(h)}</h2>{body}</div>' for h,body in g["sections"])
        cards = "".join(card(*ex) for ex in g["examples"])
        related = "".join(f'<a href="{escape(path,quote=True)}">{escape(label)}</a>' for path,label in g["related"])
        page = f"""<!doctype html>
<html lang="ar-SY" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full_title)}</title>
<meta name="description" content="{escape(g['description'],quote=True)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow">
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_SY">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{escape(full_title,quote=True)}">
<meta property="og:description" content="{escape(g['description'],quote=True)}">
<script type="application/ld+json">{schema}</script>
{analytics[0] if analytics else ''}
<style>{style}</style></head>
<body>{header}<main class="wrap"><article><div class="intro"><h1>{escape(g['title'])}</h1><p>{escape(g['intro'])}</p></div>
{sections}
<div class="group"><h2>{escape(g['example_title'])}</h2><div class="grid{' pair' if len(g['examples'])==2 else ''}">{cards}</div>
<p>اضغط على الموديل للاطّلاع على صوره وأسعاره وخياراته الحالية بحسب التوفر.</p></div>
{warranty}<div class="more"><h2>تصفّح أيضاً</h2><div class="related">{related}</div></div></article></main>
{footer}</body></html>"""
        for path in re.findall(r'<a\b[^>]*\bhref="([^"]+)"',page):
            require_link(unescape(path))
        pages[slug] = page
    for slug, page in pages.items():
        folder = output / slug
        folder.mkdir(parents=True,exist_ok=False)
        (folder / "index.html").write_text(page,encoding="utf-8")
    entries = "".join(f"<url><loc>{url}</loc></url>" for url in sorted(urls))
    revised = raw.replace("</urlset>", entries + "</urlset>", 1)
    if {n.text for n in ET.fromstring(revised).iter(ns+"loc")} != existing | urls:
        raise ValueError("Buyer-guide sitemap validation failed")
    sitemap.write_text(revised,encoding="utf-8")
    return len(pages)

print(f"Published {publish_practical_buyer_guides(output)} independent practical buyer guides.")

# Show actual product finishes on the independent buyer guide without changing
# any storefront page, product title, cover, gallery, or selected default.
def publish_kron_finish_gallery(output):
    from html import escape, unescape
    from urllib.parse import urlsplit, parse_qs
    from xml.etree import ElementTree as GalleryET
    base = "https://saad1910.com"
    product = "/shower-kron/"
    guide = "/how-to-choose-shower/"
    source = (output / product.strip("/") / "index.html").read_text(encoding="utf-8")
    schemas = []
    for value in re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', source, re.S):
        doc = json.loads(value)
        if isinstance(doc, dict) and doc.get("@type") == "ProductGroup" and doc.get("url") == base + product:
            schemas.append(doc)
    if len(schemas) != 1 or schemas[0].get("countryOfOrigin", {}).get("name") != "Germany":
        raise ValueError("KRON origin or product group changed")
    names = {"ROSE GOLD": ("روز جولد (Rose Gold)", "لمسة وردية دافئة"),
             "GOLD": ("ذهبي (Gold)", "طابع ذهبي واضح"),
             "GRAY": ("رمادي (Gray)", "تشطيب رمادي هادئ")}
    cards, images = {}, {}
    for variant in schemas[0].get("hasVariant", []):
        u = urlsplit(variant["url"])
        fields = parse_qs(u.query)
        if u.scheme != "https" or u.netloc != "saad1910.com" or u.path != product or u.fragment or set(fields) != {"color"} or len(fields["color"]) != 1:
            raise ValueError("Unexpected KRON variant link")
        color = fields["color"][0]
        if color not in names or color in cards or variant.get("countryOfOrigin", {}).get("name") != "Germany":
            raise ValueError("Unexpected KRON finish")
        photo = urlsplit(variant["image"])
        if photo.scheme != "https" or photo.netloc != "saad1910.com" or not photo.path.startswith("/assets/") or photo.query or photo.fragment or not (output / photo.path.lstrip("/")).is_file():
            raise ValueError("Missing KRON finish photo")
        if not any(f'data-gallery-src="{photo.path}"' in tag and f'data-gallery-color="{color}"' in tag
                   for tag in re.findall(r'<button\b[^>]*>', source, re.I)):
            raise ValueError("KRON variant photo does not match product gallery")
        label, detail = names[color]
        caption = f"سيستم شاور كرون الألماني بلون {label}"
        href = product + "?" + u.query
        cards[color] = (f'<a class="card" href="{escape(href, quote=True)}">'
                        f'<img width="790" height="988" src="{escape(photo.path, quote=True)}" alt="{escape(caption, quote=True)}" decoding="async" loading="lazy">'
                        f'<div class="cardbody"><h3>{escape(label)}</h3><span>{escape(detail)}</span>'
                        f'<span class="model">KRON · Made in Germany</span></div></a>')
        images[color] = base + photo.path
    if set(cards) != set(names) or len(set(images.values())) != 3:
        raise ValueError("KRON finish gallery incomplete")
    section = ('<div class="group" id="kron-finishes"><h2>ألوان سيستم شاور كرون الألماني</h2>'
               '<p>اللون جزء من تنسيق الحمّام. قارن التشطيبات الثلاثة لنفس نظام الدوش KRON، واضغط على اللون لتفتح صور الموديل وخياراته مباشرة. '
               'اختَر درجة اللون حسب تشطيبات الخلاطات والملحقات، ولاحظ أن الإضاءة قد تؤثر في مظهر اللون.</p>'
               '<div class="grid">' + "".join(cards[color] for color in names) + '</div></div>')
    page_path = output / guide.strip("/") / "index.html"
    body = page_path.read_text(encoding="utf-8")
    marker = '<div class="more"><h2>الكفالة والتوصيل</h2>'
    if body.count(marker) != 1 or 'id="kron-finishes"' in body:
        raise ValueError("Buyer guide gallery placement changed")
    old_meta = 'دليل اختيار نظام الدوش في سوريا: ضغط المياه، سيستم شاور بمقابض دوارة أو بيانو، مخارج المياه، الدفن أو التركيب الظاهر، وكفالة سعد.'
    new_meta = 'دليل اختيار نظام الدوش في سوريا: ضغط المياه، مقابض دوارة أو بيانو، وصور ألوان سيستم شاور كرون الألماني: روز جولد، ذهبي ورمادي، وكفالة سعد.'
    if body.count(old_meta) != 3:
        raise ValueError("Guide description changed")
    body = body.replace(old_meta, new_meta).replace(marker, section + "\n" + marker, 1)
    og = f'<meta property="og:image" content="{images["ROSE GOLD"]}">\n<meta property="og:image:alt" content="سيستم شاور كرون الألماني بلون روز جولد">\n'
    if body.count('</head>') != 1 or 'property="og:image"' in body:
        raise ValueError("Guide image metadata changed")
    body = body.replace('</head>', og + '</head>', 1)
    # Register the visible full-size photos against this informative landing
    # page as well as their original product page, preserving image URL identity.
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    ins = "{http://www.google.com/schemas/sitemap-image/1.1}"
    image_map = output / "product-images.xml"
    raw = image_map.read_text(encoding="utf-8")
    root = GalleryET.fromstring(raw)
    if raw.count("</urlset>") != 1 or 'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"' not in raw or any(n.findtext(ns+"loc") == base+guide for n in root.findall(ns+"url")):
        raise ValueError("Guide image sitemap collision")
    product_entry = [n for n in root.findall(ns+"url") if n.findtext(ns+"loc") == base+product]
    if len(product_entry) != 1 or not set(images.values()) <= {n.text for n in product_entry[0].iter(ins+"loc")}:
        raise ValueError("KRON product sitemap images missing")
    addition = '<url><loc>' + base + guide + '</loc>' + ''.join('<image:image><image:loc>' + escape(images[c]) + '</image:loc></image:image>' for c in names) + '</url>'
    revised = raw.replace("</urlset>", addition + "</urlset>", 1)
    if len(GalleryET.fromstring(revised).findall(ns+"url")) != len(root.findall(ns+"url")) + 1:
        raise ValueError("Guide image sitemap not valid")
    sitemap = output / "sitemap.xml"
    sitemap_raw = sitemap.read_text(encoding="utf-8")
    target = '<url><loc>' + base + guide + '</loc></url>'
    if sitemap_raw.count(target) != 1:
        raise ValueError("Original buyer guide sitemap entry not found")
    sitemap_revised = sitemap_raw.replace(target, '<url><loc>' + base + guide + '</loc><lastmod>2026-12-23</lastmod></url>', 1)
    if {n.text for n in GalleryET.fromstring(sitemap_revised).iter(ns+"loc")} != {n.text for n in GalleryET.fromstring(sitemap_raw).iter(ns+"loc")}:
        raise ValueError("Unexpected sitemap URL change")
    page_path.write_text(body, encoding="utf-8")
    image_map.write_text(revised, encoding="utf-8")
    sitemap.write_text(sitemap_revised, encoding="utf-8")
    print("Published a three-finish KRON visual comparison on the independent buyer guide.")

publish_kron_finish_gallery(output)

def publish_toilet_buyer_language(output):
    """Refine toilet search descriptions and the independent buyer guide only."""
    from html import escape
    import re
    from xml.etree import ElementTree as LocalET
    base = "https://saad1910.com/"
    descriptions = {
        "toilets": "كراسي حمام إفرنجية وتواليتات (WC) في دمشق. قارن المرحاض الأرضي والمعلّق والتواليت الذكي، وشوف الموديلات والألوان والأسعار بمتجر سعد.",
        "stand-toilets": "تواليت أرضي أو كرسي حمام إفرنجي: قارن المراحيض الأرضية بتصاميم كيندر وكنباية وسمارت، بالأبيض والألوان الفاخرة وأسعارها في متجر سعد بسوريا.",
        "wall-toilets": "مرحاض معلّق (Wall-hung WC)، كرسي تواليت جداري بخزان دفن. قارن كراسي الحمام المعلّقة بالأشكال الدائرية والمربّعة والمقاسات والألوان بمتجر سعد.",
        "floor-toilet-sofa": "كرسي أرضي كيندر أبيض (Kinder White) بتصميم كنباية، تواليت إفرنجي بنظام دفع 2027 بدون كهرباء وحوض Rimless. المقاس 65×47 سم، متجر سعد بدمشق.",
        "floor-toilet-kinder-black": "كرسي تواليت أرضي كيندر أسود (Kinder Black) بتشطيب أسود لامع وذهبي، مرحاض فاخر 2027 بنظام دفع دون كهرباء وحوض Rimless. متجر سعد بدمشق.",
        "floor-toilet-smart": "كرسي تواليت سمارت (Smart WC)، مرحاض أرضي ذكي أبيض بتشغيل دون لمس ومقعد مدفّأ وغسل وتجفيف. المقاس 60×37 سم، متجر سعد بدمشق.",
        "bathroom-fixtures-damascus": "دليل تجهيز الحمّام في دمشق: اختيار كرسي التواليت الأرضي أو المرحاض المعلّق وسمارت WC، ومقارنة المغاسل والخلاطات والشاورات عند سعد.",
        'floor-toilet-black': 'كرسي حمام أرضي أسود – 73×39 سم. تصميم أسود بخطوط بسيطة وخزان مستقيم ومقعد ذي مقدمة منحنية. متجر سعد في سوريا.',
        'floor-toilet-gray': 'مرحاض أرضي رمادي – 73×39 سم. خزان مستقيم ومقدمة مستديرة وغطاء من نفس اللون. متجر سعد في سوريا.',
        'floor-toilet-jewel-gold': 'كرسي إفرنجي أرضي جوهرة دهبي Jewel Gold – 69×37 سم. أوجه هندسية وغطاء مستطيل بلون ذهبي لامع. متجر سعد في سوريا.',
        'floor-toilet-sofa-black-gold': 'كرسي حمام إفرنجي أرضي كنباية أسود وذهبي، تصميم 2027 ونظام دفع بدون كهرباء وحوض Rimless. المقاس 65×47 سم، متجر سعد بسوريا.',
        'floor-toilet-sofa-gray-gold': 'مرحاض أرضي كنباية رمادي وذهبي (Sofa Gray and Gold)، تصميم فاخر 2027 بنظام دفع دون كهرباء وحوض Rimless. متجر سعد بدمشق.',
        'floor-toilet-st-501': 'كرسي إفرنجي أرضي زهري S.T 501 – 70×38 سم. مساحات بيضاء بعروق رمادية على الخزان والقاعدة وغطاء أبيض. متجر سعد في سوريا.',
        'floor-toilet-st-601-w': 'كرسي حمام أرضي أسطواني S.T 601 W – أبيض – 73×39 سم. خزان مستقيم وغطاء يتبع استدارة المقعد. متجر سعد في سوريا.',
        'floor-toilet-st-605': 'مرحاض أرضي بريتون S.T 605 – ذهبي – 73×39 سم. خطوط بيضاء أفقية حول الخزان والقاعدة مع غطاء دهبي لامع. متجر سعد في سوريا.',
        'floor-toilet-st-606': 'كرسي إفرنجي أرضي آوجي S.T 606 – ذهبي – 73×39 سم. زخرفة شبكية دهبية مع غطاء لامع. متجر سعد في سوريا.',
        'floor-toilet-st-607': 'كرسي حمام أرضي أرابيسك S.T 607 – ذهبي – 73×39 سم. زخارف نباتية داكنة ودهبية مع غطاء لامع. متجر سعد في سوريا.',
        'floor-toilet-st-701-w': 'مرحاض أرضي كيوب S.T 701 W – أبيض – 69×36 سم. هيكل مربع الحواف وزوايا مدوّرة بخفة وغطاء مستطيل. متجر سعد في سوريا.',
        'floor-toilet-st-801-w': 'كرسي إفرنجي أرضي جوهرة S.T 801 W – أبيض – 69×37 سم. تصميم هندسي متعدد الأوجه وغطاء مستطيل. متجر سعد في سوريا.',
        'floor-toilet-versace-gold': 'كرسي حمام أرضي فيرزاتشي دهبي Versace Gold – 73×39 سم. سطح ذهبي لامع مع شريط هندسي على الخزان والتواليت. متجر سعد في سوريا.',
        'wall-toilet-3002': 'مرحاض معلق نفخ 3002 – ذهبي – 52×38 سم. واجهة منحنية بتشطيب دهبي وغطاء أبيض. متجر سعد في سوريا.',
        'wall-toilet-antique-arabesque': 'كرسي حمام معلق أرابيسك آنتيك Antique Arabesque – أسود لامع وذهبي – 49×36 سم. زخرفة دهبية بارزة أسفل الغطاء. متجر سعد في سوريا.',
        'wall-toilet-blue': 'كرسي إفرنجي معلق إيطالي أزرق – 49×36 سم. غطاء بنفس اللون. متجر سعد في سوريا.',
        'wall-toilet-bubbles-g01-01': 'كرسي تواليت جداري بابلز أبيض Bubbles G01-01 – 53×38 سم. أوجه مثلثية بارزة وغطاء أبيض. متجر سعد في سوريا.',
        'wall-toilet-bubbles-g01-02': 'مرحاض معلق بابلز أسود Bubbles G01-02 – 53×38 سم. أوجه مثلثية بارزة وغطاء أسود. متجر سعد في سوريا.',
        'wall-toilet-bubbles-g01-32': 'كرسي حمام معلق بابلز دهبي Bubbles G01-32 – 53×38 سم. أوجه مثلثية بارزة وغطاء ذهبي. متجر سعد في سوريا.',
        'wall-toilet-bubbles-g01-33': 'كرسي إفرنجي معلق بابلز روز جولد Bubbles G01-33 – 53×38 سم. أوجه مثلثية بارزة وغطاء روز غولد. متجر سعد في سوريا.',
        'wall-toilet-bubbles-g01-38': 'كرسي تواليت جداري بابلز كروم Bubbles G01-38 – 53×38 سم. أوجه مثلثية بارزة وغطاء أبيض. متجر سعد في سوريا.',
        'wall-toilet-cube': 'مرحاض معلق مربع Cube – أبيض – 52×36 سم. زوايا مستديرة وغطاء مسطّح. متجر سعد في سوريا.',
        'wall-toilet-cube-glossy-black': 'كرسي حمام معلق مربع أسود لامع Cube – 52×36 سم. حواف مستديرة وتصميم كيوب جداري. متجر سعد في سوريا.',
        'wall-toilet-cube-gray': 'كرسي إفرنجي معلق مربع رمادي Cube – 52×36 سم. حواف مستديرة وتصميم كيوب جداري. متجر سعد في سوريا.',
        'wall-toilet-cube-matt-black': 'كرسي تواليت جداري مربع أسود مطفي Cube – 52×36 سم. حواف مستديرة وتشطيب أسود مت. متجر سعد في سوريا.',
        'wall-toilet-honeycomb': 'مرحاض معلق بنقشة هندسية لشبكة النحل Honeycomb – ذهبي وأسود لامع – 51×36 سم. متجر سعد في سوريا.',
        'wall-toilet-leopard': 'كرسي حمام معلق بنقشة النمر Leopard – ذهبي وأسود لامع – 51×36 سم. متجر سعد في سوريا.',
        'wall-toilet-marble': 'كرسي إفرنجي معلق ماربل Marble – 49×36 سم. تشطيب غرانيت لامع بعروق رمادية مائلة للأزرق وخطوط دهبية. متجر سعد في سوريا.',
        'wall-toilet-milano-1b': 'كرسي تواليت جداري ميلانو أسود Milano 1B – أسود لامع – 52×37 سم. تصميم إيطالي متعدد الأوجه. متجر سعد في سوريا.',
        'wall-toilet-milano-1w': 'مرحاض معلق ميلانو أبيض Milano 1W – 52×37 سم. تصميم إيطالي متعدد الأوجه وتشطيب أبيض. متجر سعد في سوريا.',
        'wall-toilet-nero-7': 'كرسي حمام معلق نيرو 7 Nero 7 – أسود لامع وذهبي – 52×36 سم. خط دهبي حول الغطاء وزوايا مستديرة. متجر سعد في سوريا.',
        'wall-toilet-nero-9': 'كرسي إفرنجي معلق نيرو 9 Nero 9 – أسود لامع وذهبي – 55×37 سم. واجهة منحنية وخط دهبي أسفل الغطاء. متجر سعد في سوريا.',
        'wall-toilet-nero-marquina': 'كرسي تواليت جداري أسود مرخم Nero Marquina – 49×36 سم. عروق فاتحة على الواجهة والغطاء. متجر سعد في سوريا.',
        'wall-toilet-red': 'مرحاض معلق إيطالي أحمر – 49×36 سم. غطاء بنفس اللون. متجر سعد في سوريا.',
        'wall-toilet-round': 'كرسي حمام معلق مدور Round – أبيض – 49×36 سم. واجهة مستديرة وغطاء يتبع انحناءة الحوض. متجر سعد في سوريا.',
        'wall-toilet-round-gray': 'كرسي إفرنجي معلق رمادي مدور Round – 49×36 سم. واجهة مستديرة وغطاء يتبع انحناءة الحوض. متجر سعد في سوريا.',
        'wall-toilet-round-ivore': 'كرسي تواليت جداري بيج مدور Round – عاجي – 49×36 سم. تشطيب بيج عاجي وواجهة مستديرة. متجر سعد في سوريا.',
        'wall-toilet-round-matt-black': 'مرحاض معلق دائري أسود مطفي Round – 49×36 سم. واجهة مستديرة وتشطيب أسود مت. متجر سعد في سوريا.',
        'wall-toilet-st-b02': 'كرسي حمام معلق موزاييك كروم S.T B02 – 51×36 سم. زخرفة موزاييك وغطاء أسود لامع. متجر سعد في سوريا.',
        'wall-toilet-st-b03': 'كرسي إفرنجي معلق كارويات أسود ودهبي S.T B03 – 51×36 سم. خطوط كارويات ولوحة ذهبية على الواجهة. متجر سعد في سوريا.',
        'wall-toilet-st-b05': 'كرسي تواليت جداري دهبي بخط أسود S.T B05 – 51×36 سم. جسم ذهبي لامع وغطاء أسود. متجر سعد في سوريا.',
        'wall-toilet-st-b06': 'مرحاض معلق أسود بزخرفة هندسية نجمية S.T B06 – أسود وذهبي – 51×36 سم. غطاء دهبي. متجر سعد في سوريا.',
        'wall-toilet-st-b07': 'كرسي حمام معلق أسود بخط دهبي S.T B07 – 51×36 سم. سطح أسود لامع وخط ذهبي على الواجهة. متجر سعد في سوريا.',
        'wall-toilet-st-b09': 'كرسي إفرنجي معلق أسود بخط براش غولد S.T B09 – 51×36 سم. خط ذهبي مفرّش على الجانب والواجهة. متجر سعد في سوريا.',
        'wall-toilet-st-w08': 'كرسي تواليت جداري أبيض بخط دهبي S.T W08 – 51×36 سم. خط ذهبي لامع وغطاء أبيض. متجر سعد في سوريا.',
        'wall-toilet-st-w10': 'مرحاض معلق أبيض بخط براش غولد S.T W10 – 51×36 سم. خط ذهبي مفرّش ينحني على الواجهة. متجر سعد في سوريا.',
        'wall-toilet-st-w12': 'كرسي حمام معلق كارويات أبيض ودهبي S.T W12 – 51×36 سم. واجهة ذهبية وغطاء أبيض. متجر سعد في سوريا.',
        'wall-toilet-st-w13': 'كرسي إفرنجي معلق كروم S.T W13 – 51×36 سم. واجهة كروم عاكسة وغطاء أبيض. متجر سعد في سوريا.',
        'wall-toilet-statuario': 'كرسي تواليت جداري أبيض مرخم Statuario – 49×36 سم. عروق رمادية ولمسات دافئة على الواجهة والغطاء. متجر سعد في سوريا.',
        'wall-toilet-stone-veneer-gold': 'مرحاض معلق محجر دهبي Stone veneer – 54×37 سم. سطح محجّر بنقشة بارزة وتشطيب ذهبي وغطاء أسود. متجر سعد في سوريا.',
        'wall-toilet-stone-veneer-rose-gold': 'كرسي حمام معلق محجر روز جولد Stone veneer – 54×37 سم. سطح محجّر بتشطيب روز غولد وغطاء أسود. متجر سعد في سوريا.',
        'wall-toilet-yellow': 'كرسي إفرنجي معلق إيطالي أصفر – 49×36 سم. غطاء بنفس اللون. متجر سعد في سوريا.',
    }
    meta = re.compile(r'(<meta\s+name="description"\s+content=")([^"]*)(")', re.I)
    marker = '<div class="more"><h2>تصفّح أيضاً</h2>'
    guide_slug = "bathroom-fixtures-damascus"
    guide_section = '''
<div class="group" id="toilet-buying-guide">
  <h2>اختيار كرسي التواليت أو المرحاض (WC)</h2>
  <p>منسمّيه بسوريا كرسي حمام أو كرسي إفرنجي، وبكتالوجات الأدوات الصحية بلبنان بتلاقيه باسم تواليت أو مرحاض أو WC. وإذا عم تسأل عن حجر تواليت، حدّد إذا المطلوب الكرسي الكامل أو الحوض أو الغطاء وحده لتختار القطعة الصح.</p>
  <h3>تواليت أرضي أم كرسي معلق؟</h3>
  <p><a href="/stand-toilets/">المرحاض الأرضي (Floor-standing WC)</a> بيتثبت على الأرض. قارن طول الكرسي وعرضه وموقع الصرف ومكان فتح الباب. أما <a href="/wall-toilets/">التواليت المعلق أو الجداري (Wall-hung WC)</a>، اللي منسميه كمان كرسي دفن أو تواليت دفن، فبيحتاج خزان دفن ودعامة مناسبة؛ تأكد من التمديدات قبل اختيار الموديل.</p>
  <h3>كرسي كنباية أم تواليت سمارت؟</h3>
  <p>تصميم كيندر بشكل الكنباية متوفر باللون <a href="/floor-toilet-sofa/">الأبيض</a> و<a href="/floor-toilet-kinder-black/">الأسود اللامع بخط ذهبي</a>؛ كلاهما بنظام دفع بدون كهرباء وحوض Rimless بدون حافة داخلية. أما <a href="/floor-toilet-smart/">المرحاض الذكي أو تواليت سمارت (Smart WC)</a> فبيجمع بين التشغيل بدون لمس، المقعد المدفأ، الغسل والتجفيف. قارن الصور والمواصفات والأسعار الحالية لكل موديل قبل الشراء.</p>
  <p><a href="/toilets/">تصفّح جميع كراسي التواليت الأرضية والمعلّقة</a> في متجر سعد، مع خدمة الشحن داخل سوريا.</p>
</div>'''
    changed = []
    docs = {}
    for slug, description in descriptions.items():
        page = output / slug / "index.html"
        if not page.is_file():
            print(f"Toilet search note: missing optional page {slug}")
            continue
        doc = page.read_text(encoding="utf-8")
        boundary = doc.find("</head>")
        if boundary < 0:
            boundary = doc.find('<div class="app"')
        head = doc[:boundary] if boundary >= 0 else ""
        if f'<link rel="canonical" href="{base}{slug}/">' not in head or len(meta.findall(head)) != 1:
            print(f"Toilet search note: skipped unexpected canonical/head for {slug}")
            continue
        docs[slug] = (page, doc, boundary)
    for slug, (page, doc, boundary) in docs.items():
        head, body = doc[:boundary], doc[boundary:]
        if slug == guide_slug:
            required = {"toilets", "stand-toilets", "wall-toilets", "floor-toilet-sofa", "floor-toilet-kinder-black", "floor-toilet-smart"}
            if not required.issubset(docs) or marker not in body or body.count(marker) != 1:
                print("Toilet search note: guide section skipped; check destinations or guide marker")
                continue
            if 'id="toilet-buying-guide"' not in body:
                body = body.replace(marker, guide_section + marker, 1)
        revised = meta.sub(lambda m: m[1] + escape(descriptions[slug], quote=True) + m[3], head, count=1) + body
        if revised != doc:
            page.write_text(revised, encoding="utf-8")
            changed.append(slug)
    if guide_slug in changed:
        sitemap = output / "sitemap.xml"
        if sitemap.is_file():
            raw = sitemap.read_text(encoding="utf-8")
            target = re.compile(r'(<url>\s*<loc>' + re.escape(base + guide_slug + "/") + r'</loc>)\s*(?:<lastmod>[^<]+</lastmod>\s*)?(</url>)')
            revised, matches = target.subn(r'\g<1><lastmod>2026-12-23</lastmod>\g<2>', raw)
            if matches == 1 and set(n.text for n in LocalET.fromstring(raw).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')) == set(n.text for n in LocalET.fromstring(revised).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')):
                sitemap.write_text(revised, encoding="utf-8")
            else:
                print("Toilet search note: existing guide sitemap unchanged")
    print(f"Refined {len(changed)} exact toilet and independent guide pages.")
    return changed

publish_toilet_buyer_language(output)

# Target the real granite-basin buying query. The only existing store-page
# change is its search snippet; the guide and its inbound link are separate.
def publish_granite_buyer_language(output):
    from html import escape
    base = "https://saad1910.com/"
    category = output / "granite-basins/index.html"
    guide = output / "bathroom-fixtures-damascus/index.html"
    new_guide = output / "how-to-choose-granite-basin/index.html"
    if not all(p.is_file() for p in (category, guide, new_guide)):
        raise ValueError("Missing granite buyer page")
    original_category = category.read_text(encoding="utf-8")
    boundary = original_category.find("</head>")
    if boundary < 0:
        boundary = original_category.find('<div class="app"')
    head, body = original_category[:boundary], original_category[boundary:]
    meta = re.compile(r'(<meta\s+name="description"\s+content=")([^"]*)(")', re.I)
    if boundary < 0 or len(meta.findall(head)) != 1 or f'<link rel="canonical" href="{base}granite-basins/">' not in head:
        raise ValueError("Unexpected granite category head")
    description = "مغاسل غرانيت للحمام في دمشق: قارن مقاسات 60×50 و80×50 و120×50 سم بحوضين، والمغاسل المضاءة ومغاسل الوضوء. الصور والأسعار في متجر سعد."
    category_text = meta.sub(lambda m: m[1]+escape(description, quote=True)+m[3],head,count=1)+body
    guide_text = guide.read_text(encoding="utf-8")
    marker = '<div class="more"><h2>تصفّح أيضاً</h2><div class="related">'
    if guide_text.count(marker) != 1 or '/how-to-choose-granite-basin/' in guide_text:
        raise ValueError("Unexpected independent bathroom guide links")
    guide_text = guide_text.replace(marker, marker+'<a href="/how-to-choose-granite-basin/">دليل اختيار مغسلة الغرانيت</a>',1)
    sitemap = output / "sitemap.xml"
    raw = sitemap.read_text(encoding="utf-8")
    revised = raw
    for slug in ("granite-basins","bathroom-fixtures-damascus","how-to-choose-granite-basin"):
        target = re.compile(r'(<url>\s*<loc>' + re.escape(base + slug + "/") + r'</loc>)\s*(?:<lastmod>[^<]+</lastmod>\s*)?(</url>)')
        revised, matches = target.subn(r'\g<1><lastmod>2026-12-28</lastmod>\g<2>',revised)
        if matches != 1:
            raise ValueError("Missing or repeated granite guide sitemap URL: "+slug)
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
    if [n.text for n in ET.fromstring(raw).iter(ns)] != [n.text for n in ET.fromstring(revised).iter(ns)]:
        raise ValueError("Granite guide sitemap changed URL set")
    category.write_text(category_text,encoding="utf-8")
    guide.write_text(guide_text,encoding="utf-8")
    sitemap.write_text(revised,encoding="utf-8")

publish_granite_buyer_language(output)

# Two-page preload pilot: move discovery of the already-rendered main image
# into the head, without changing its source, dimensions, or page body.
def preload_pilot_product_heroes(output):
    from html import escape, unescape
    from urllib.parse import urlsplit
    changed = []
    for slug in ("avatar", "anello"):
        page = output / slug / "index.html"
        if not page.is_file():
            continue
        doc = page.read_text(encoding="utf-8")
        boundary = doc.find("</head>")
        if boundary < 0:
            boundary = doc.find('<div class="app"')
        if boundary < 0:
            continue
        head, body = doc[:boundary], doc[boundary:]
        if f'<link rel="canonical" href="https://saad1910.com/{slug}/">' not in head:
            continue
        if not re.search(r'<html\b[^>]*\bdata-screen="'+re.escape(slug)+r'"', head):
            continue
        section = re.search(r'<section\b[^>]*\bid="'+re.escape(slug)+r'"[^>]*>.*?</section>', body, re.S)
        if not section or re.search(r'<button\b[^>]*\bdata-color=', section[0]):
            # Unknown or multiple colour selection: avoid preloading the wrong finish.
            continue
        hero = re.search(r'<div class="product-image">\s*(<img\b[^>]*>)', section[0])
        if not hero or 'fetchpriority="high"' not in hero[1] or 'srcset=' in hero[1] or 'loading="lazy"' in hero[1]:
            continue
        match = re.search(r'\bsrc="([^"]+)"', hero[1])
        if not match:
            continue
        src = unescape(match[1])
        parts = urlsplit(src)
        if not src.startswith("/assets/") or parts.scheme or parts.netloc or parts.query or parts.fragment or ".." in parts.path.split("/") or not (output / parts.path.lstrip("/")).is_file():
            continue
        if re.search(r'<link\b[^>]*\brel="preload"[^>]*\bas="image"',head):
            continue
        charset = '<meta charset="utf-8">'
        if head.count(charset) != 1:
            continue
        tag = '<link rel="preload" as="image" fetchpriority="high" href="'+escape(src,quote=True)+'" data-hero-preload-pilot>'
        page.write_text(head.replace(charset, charset+"\n"+tag, 1)+body,encoding="utf-8")
        changed.append(slug)
    print("Preloaded existing hero images for pilot:", changed)
    return changed

preload_pilot_product_heroes(output)

def rename_turki_basin_tap(output):
    """Owner-approved single Arabic product-name correction; preserve model identity."""
    old, new = 'حنفية جرن توكي', 'حنفية جرن تركي'
    re_catalog = re.compile(r'(?<=src=")/assets/storefront-catalog-[a-f0-9]+\.js(?=")')
    home = (output/'index.html').read_text(encoding='utf-8')
    ref, = set(re_catalog.findall(home))
    catalog_path = output / ref.lstrip('/')
    catalog = catalog_path.read_text(encoding='utf-8')
    entry = re.search(r'(?m)^\s*"toki-basin-tap":\s*\{[^\n]+\}', catalog)
    if not entry or entry[0].count(old) != 3 or catalog.count(old) != 3:
        raise ValueError('Unexpected Turkish tap catalog-name source')
    updated = catalog[:entry.start()] + entry[0].replace(old,new) + catalog[entry.end():]
    new_ref = asset(output,'storefront-catalog.js',updated.encode('utf-8'))
    for page in output.rglob('*.html'):
        if page.relative_to(output).parts[0] in ('admin','order-invoice'):
            continue
        doc = page.read_text(encoding='utf-8')
        changed=doc.replace(old,new).replace('src="'+ref+'"','src="'+new_ref+'"')
        if changed != doc:
            page.write_text(changed,encoding='utf-8')
    for fname in ('product-images.xml',):
        p=output/fname
        if p.is_file():
            doc=p.read_text(encoding='utf-8')
            if old in doc:p.write_text(doc.replace(old,new),encoding='utf-8')
    detail=(output/'toki-basin-tap'/'index.html').read_text(encoding='utf-8')
    card=(output/'antique-collection'/'index.html').read_text(encoding='utf-8')
    if new not in detail or new not in card or old in detail or old in card:
        raise ValueError('Turkish tap card/title did not update')
    return new_ref

print("Corrected Arabic Turkish tap name:", rename_turki_basin_tap(output))

# An actual buyer's comparison for the existing independent kitchen guide.
# Verify the relevant public product facts against the generated detail pages;
# if a future catalog edit invalidates them, omit rather than publish stale facts.
def publish_piano_decision_comparison(output):
    from html import escape, unescape
    guide = output/'how-to-choose-kitchen-sink'/'index.html'
    sitemap = output/'sitemap.xml'
    if not guide.is_file() or not sitemap.is_file():
        return False
    base='https://saad1910.com/'
    checks=(('piano-five-key-sink','حوض مجلى بيانو 5 مفاتيح','75x45','201','5 مفاتيح للتحكم'),
            ('piano-five-function-304','حوض مجلى بيانو 5 حركات 304','80x50','304','5 وظائف'))
    for slug,title,size,grade,control in checks:
        path=output/slug/'index.html'
        if not path.is_file(): return False
        text=path.read_text(encoding='utf-8')
        if f'<link rel="canonical" href="{base}{slug}/">' not in text: return False
        m=re.search(r'<section\b[^>]*\bid="'+re.escape(slug)+r'"[^>]*>.*?</section>',text,re.S)
        if not m: return False
        detail=' '.join(unescape(re.sub(r'<[^>]+>',' ',m[0])).split())
        if not all(v in detail for v in (title,size,grade,control,'حنفية منفصلة لمياه الشرب','شلّالان','شاشة تعرض درجة حرارة الماء','لوح تقطيع خشبي')):
            return False
    doc=guide.read_text(encoding='utf-8')
    marker='<div class="group"><h2>قائمة قبل الطلب</h2>'
    if doc.count(marker)!=1 or 'id="piano-model-compare"' in doc:
        return False
    compare='''<div class="group" id="piano-model-compare"><h2>مجلى بيانو 201 أو 304 بخمسة مفاتيح: شو الفرق بين الموديلين؟</h2>
<p>إذا عم تقارن بين مجلى البيانو الصغير والكبير من متجر سعد، فالاختلاف المؤكّد بين هالموديلين هو المقاس الخارجي ودرجة الستانلس المعلنة، وليس فقط طريقة التحكم.</p>
<div style="overflow-x:auto"><table aria-label="مقارنة مواصفات أحواض البيانو" style="width:100%;border-collapse:collapse;min-width:290px"><thead><tr><th scope="col" style="padding:.65rem;text-align:right;border-bottom:1px solid var(--muted)">المواصفة</th><th scope="col" style="padding:.65rem;text-align:right;border-bottom:1px solid var(--muted)"><a href="/piano-five-key-sink/">بيانو 5 مفاتيح</a></th><th scope="col" style="padding:.65rem;text-align:right;border-bottom:1px solid var(--muted)"><a href="/piano-five-function-304/">بيانو 5 حركات 304</a></th></tr></thead><tbody>
<tr><th scope="row" style="padding:.65rem;text-align:right">المقاس الخارجي</th><td style="padding:.65rem"><bdi>75 × 45 cm</bdi></td><td style="padding:.65rem"><bdi>80 × 50 cm</bdi></td></tr>
<tr><th scope="row" style="padding:.65rem;text-align:right">درجة الستانلس</th><td style="padding:.65rem">201</td><td style="padding:.65rem">304</td></tr>
<tr><th scope="row" style="padding:.65rem;text-align:right">مفاتيح التحكم</th><td style="padding:.65rem">5</td><td style="padding:.65rem">5</td></tr>
<tr><th scope="row" style="padding:.65rem;text-align:right">الصورة والسعر والتوفر</th><td style="padding:.65rem"><a href="/piano-five-key-sink/">عرض الموديل</a></td><td style="padding:.65rem"><a href="/piano-five-function-304/">عرض الموديل</a></td></tr></tbody></table></div>
<p><strong>شو المشترك بينهما؟</strong> حسب مواصفات الموديلين: خلاط رئيسي برأس سحب، خط منفصل لمياه الشرب، شلالان، قاعدة لغسل الكاسات، شاشة حرارة تعمل بتدفق المياه، سلتان ولوح تقطيع.</p>
<p><strong>إذا بدك 304 تحديداً:</strong> المقاس 80 × 50 سم هو خيار البيانو ذي الخمسة مفاتيح في هذه المقارنة. وإذا مساحة الرخامة محدودة، قارن 75 × 45 سم، لكن لا تعتمد هالأرقام كقياس فتحة القص؛ اطلب من الفني قالب تركيب الموديل قبل قص الرخامة.</p>
<p>لخيارات مختلفة، شوف أيضاً <a href="/piano-sink-2027/">بيانو إصدار 2027 مع قاعدة موبايل</a> و<a href="/smart-seven-key-sink-304/">سمارت 7 مفاتيح 304</a>. راجع كل بطاقة لمعرفة المواصفات والملحقات والتوفر الفعلي قبل الطلب.</p></div>'''
    for url in set(re.findall(r'href="(/[^"]+)"',compare)):
        if not (output/url.lstrip('/')/'index.html').is_file(): return False
    raw=sitemap.read_text(encoding='utf-8')
    target=re.compile(r'(<url>\s*<loc>'+re.escape(base+'how-to-choose-kitchen-sink/')+r'</loc>)\s*(?:<lastmod>[^<]+</lastmod>\s*)?(</url>)')
    changed,count=target.subn(r'\g<1><lastmod>2026-12-28</lastmod>\g<2>',raw)
    if count!=1: return False
    ns='{http://www.sitemaps.org/schemas/sitemap/0.9}loc'
    if [n.text for n in ET.fromstring(raw).iter(ns)] != [n.text for n in ET.fromstring(changed).iter(ns)]: return False
    guide.write_text(doc.replace(marker,compare+marker,1),encoding='utf-8')
    sitemap.write_text(changed,encoding='utf-8')
    return True

print('Independent Piano decision comparison:',publish_piano_decision_comparison(output))

# Public IndexNow domain ownership key and content-change manifest. No visible UI.
_indexnow_key = 'd38c386527b14818837b7bcc57650a4e'
(output / f'{_indexnow_key}.txt').write_text(_indexnow_key, encoding='utf-8')
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

class _IndexNowFingerprint(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.screen = None
        self.depth = 0
        self.active = []
        self.meta = []
        self.special = None
    def _emit(self, data):
        if self.depth:
            self.active.append(data)
        if self.special:
            self.meta.append(data)
    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'html':
            self.screen = attributes.get('data-screen')
        if tag == 'section' and (self.depth or (self.screen and attributes.get('id') == self.screen)):
            self.depth += 1
        raw = self.get_starttag_text()
        if tag == 'title' or (tag == 'script' and attributes.get('type') == 'application/ld+json'):
            self.special = tag
        if tag == 'meta' and (attributes.get('name') in {'description','robots'} or (attributes.get('property') or '').startswith('og:')):
            self.meta.append(raw)
        if tag == 'link' and attributes.get('rel') == 'canonical':
            self.meta.append(raw)
        self._emit(raw)
    def handle_endtag(self, tag):
        self._emit(f'</{tag}>')
        if tag == self.special:
            self.special = None
        if tag == 'section' and self.depth:
            self.depth -= 1
    def handle_data(self, data):
        self._emit(data)
    def handle_entityref(self, name):
        self._emit(f'&{name};')
    def handle_charref(self, name):
        self._emit(f'&#{name};')
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag,attrs)
        self.handle_endtag(tag)
    def fingerprint(self, markup):
        self.feed(markup)
        relevant = '\n'.join(self.meta + self.active) if self.active else markup
        relevant = re.sub(r'(/assets/[^"\s<>?]+)-[a-f0-9]{12}(\.(?:css|js))',r'\1\2',relevant)
        return sha256(relevant.encode('utf-8')).hexdigest()

_indexnow_fingerprints = {}
for _loc in ET.parse(output/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
    _url = (_loc.text or '').strip()
    _parsed = urlsplit(_url)
    if _parsed.scheme!='https' or _parsed.netloc!='saad1910.com' or _parsed.query or _parsed.fragment:
        continue
    _rel = unquote(_parsed.path).lstrip('/')
    if '..' in _rel.split('/'):
        continue
    _html = output / (_rel+'index.html' if _parsed.path.endswith('/') else _rel)
    if _html.suffix.lower() != '.html' or not _html.is_file():
        continue
    _indexnow_fingerprints[_url] = _IndexNowFingerprint().fingerprint(_html.read_text(encoding='utf-8'))
(output/'indexnow-manifest.json').write_text(json.dumps(_indexnow_fingerprints,sort_keys=True,separators=(',',':')),encoding='utf-8')
print(f"Published IndexNow key and fingerprints for {len(_indexnow_fingerprints)} canonical URLs.")
