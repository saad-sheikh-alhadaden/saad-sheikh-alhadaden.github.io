"""Verify storefront source files and build the Cloudflare Pages output."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile

from android_download import publish_android_download
from branches_page import optimize_branches
from cube_product_page import slim_cube_product_page
from catalog_search import install_catalog_search
from catalogue_home import install_catalogue
from category_pages import build_category_pages
from collections_page import publish_collections
from currency import install_currency
from image_filenames import publish_image_filenames
from home_showcase import asset, install_showcase
from java_editions import update_java_editions
from java_search_pages import install_java_search_pages
from milano import align_milano_branding
from optimize import optimize_pages
from stand_toilets import add_stand_toilets
from store_collections import install_collections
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
    if page.relative_to(output).parts[0] == "admin":
        continue
    html = page.read_text()
    charset = '<meta charset="utf-8">'
    if charset not in html:
        raise ValueError(f"Missing charset for storefront analytics: {page.relative_to(output)}")
    page.write_text(html.replace(charset, charset + "\n" + tag, 1))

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

asset_links = output / ".well-known" / "assetlinks.json"
asset_links.parent.mkdir(exist_ok=True)
copyfile(package / "assetlinks.json", asset_links)

print(f"Prepared {len(manifest)} verified storefront files and the custom 404 page.")
