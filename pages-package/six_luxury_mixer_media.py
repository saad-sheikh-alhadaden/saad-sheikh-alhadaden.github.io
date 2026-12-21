"""Use the owner-supplied photo for each of the six existing mixer variants."""
import json
from pathlib import Path
import re

from card_only_cover import set_attrs
from home_showcase import asset

SOURCE = Path(__file__).with_name("six-luxury-mixers-media")
SLUGS = {"CHROME-1": "sd50102-c", "CHROME-2": "m2408c-f",
         "BLACK-1": "m2381b-f", "BLACK-2": "sd50103-mb",
         "GOLD-1": "a2066-g", "GOLD-2": "a3002-g"}
OLD = {key: f"/assets/luxury-3-outlet-{key.lower()}.webp" for key in SLUGS}
OLD_PHOTO = re.compile("|".join(map(re.escape, OLD.values())))
IMAGES = re.compile(r'<img\b[^>]*\b(?:src|data-deferred-card-src)="(/assets/luxury-3-outlet-(?:chrome|black|gold)-[12]\.webp)"[^>]*>')
CATALOG = re.compile(r'("luxury-3-outlet"\s*:\s*\{[^{}]*?"?images"?\s*:\s*)(\{[^{}]*\})')


def published(output):
    photos = {}
    for key, name in SLUGS.items():
        filename = f"{name}-saad-refresh.webp"
        photos[key] = asset(output, filename, (SOURCE / filename).read_bytes())
    return photos


def luxury_six_catalog_images(main, output):
    photos = published(output)

    def revise(m):
        if json.loads(m[2]) != OLD:
            raise ValueError("Unexpected six-mixer catalog finish map")
        return m[1] + json.dumps(photos)

    main, count = CATALOG.subn(revise, main)
    if count != 1:
        raise ValueError("Expected one six-mixer catalog record")
    return main


def install_luxury_six_photos(output):
    photos = published(output)
    replacements = {old: photos[key] for key, old in OLD.items()}
    models = output / "luxury-3-outlet/index.html"
    raw = models.read_text(encoding="utf-8")
    if not all(path in raw for path in OLD.values()):
        raise ValueError("Missing original model photos from the shared mixer page")

    def rewrite_image(m):
        tag = m[0]
        source = "data-deferred-card-src" if "data-deferred-card-src=" in tag else "src"
        width = 92 if 'width="92"' in tag else 790
        height = 115 if width == 92 else 988
        return set_attrs(tag, {source: replacements[m[1]], "width": width, "height": height},
                         ("srcset", "sizes"))

    def rewrite(text):
        text = IMAGES.sub(rewrite_image, text)
        return OLD_PHOTO.sub(lambda m: replacements[m[0]], text)

    for path in output.rglob("index.html"):
        original = path.read_text(encoding="utf-8")
        revised = rewrite(original)
        if revised != original:
            path.write_text(revised, encoding="utf-8")
    sitemap = output / "product-images.xml"
    sitemap.write_text(rewrite(sitemap.read_text(encoding="utf-8")), encoding="utf-8")
