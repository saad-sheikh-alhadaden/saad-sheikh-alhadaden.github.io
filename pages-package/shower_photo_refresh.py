"""Install the approved 790 x 988 photos for concealed shower, basin, toilet, and specialty mixer models."""

import json
import re
from pathlib import Path

from home_showcase import asset
from image_filenames import _publish_photo_aliases

VELATO = [f"velato-shower-brushed-rose-gold-{i}.webp" for i in range(1, 7)]
OCTAGON = [f"cinematic-octagon-shower-{i}.webp" for i in range(1, 5)]
ECLIPSE = [f"cinematic-eclipse-shower-{color}-{i}.webp" for color in ("black", "chrome") for i in range(1, 6)]
LUNAIRE = [f"cinematic-lunaire-shower-{color}-1.webp" for color in ("rose-gold", "chrome", "gray", "white")]
SPHERE2 = [f"sphere-2-shower-{color}.webp" for color in ("brushed-gold", "gray", "chrome", "black")]
CUBE2 = [f"cube-2-shower-{color}.webp" for color in ("gray", "chrome", "black", "brushed-gold")]
CUBE3 = [f"cube-shower-{color}.webp" for color in ("brushed-gold", "chrome", "black", "gold", "gray")]
CASCATA_CHROME = [f"cinematic-cascata-chrome-shower-{i}.webp" for i in range(1, 6)]
CASCATA_GOLD = [f"cinematic-cascata-shower-{i}.webp" for i in range(1, 6)]
STGR = [f"cinematic-stgr-shower-{i}.webp" for i in range(1, 6)]
BASIN_M2YH = [f"stbl-basin-{color}-{i}.webp" for color in ("black", "gray", "brushed-gold") for i in range(1, 4)]
BASIN_20019 = ["stgr-basin-gray-water.webp", "stgr-basin-brushed-gold-water.webp",
               "stgr-basin-black-front.webp", "stgr-basin-chrome-front.webp"]
BASIN_222 = [f"cinematic-cascata-chrome-basin-{i}.webp" for i in range(1, 4)]
BASIN_AZ003 = [f"cinematic-cascata-basin-{i}.webp" for i in range(1, 4)]
PRODUCT = {
    "st-56570": [f"st56570-brushed-gold-{i:02}.webp" for i in range(1, 8)],
    "st-56560": [f"st56560-light-gray-{i:02}.webp" for i in range(1, 5)],
    "st-w102": [f"stw102-black-{i:02}.webp" for i in range(1, 6)],
    "st-w101": [f"stw101-black-portrait-{i:02}.webp" for i in range(1, 5)],
    "st-0047": [
        *[f"st0047-brushed-rose-gold-{i:02}.webp" for i in range(1, 11)],
        *[f"st0047-black-{i:02}.webp" for i in range(1, 11)],
        *[f"st0047-white-{i:02}.webp" for i in range(1, 11)],
        *[f"st0047-brushed-gold-{i:02}.webp" for i in range(1, 11)],
        *[f"st0047-gray-{i:02}.webp" for i in range(1, 10)],
    ],
    "st-307840": [
        *[f"st307840-gray-0{i}.webp" for i in range(1, 6)],
        *[f"st307840-black-0{i}.webp" for i in range(1, 6)],
        *[f"st307840-chrome-0{i}.webp" for i in range(1, 6)],
        *[f"st307840-white-0{i}.webp" for i in range(1, 6)],
    ],
    "st-111000": [
        *[f"st111000-black-0{i}.webp" for i in range(1, 8)],
        *[f"st111000-chrome-0{i}.webp" for i in range(1, 8)],
    ],
    "st-gr-concealed-toilet": [
        "stgr-toilet-gray.webp",
        "stgr-toilet-brushed-gold.webp",
        "stgr-toilet-black.webp",
        "stgr-toilet-chrome.webp",
    ],
    "st-gu-concealed-toilet": [
        "stgu-toilet-brushed-gold.webp",
        "stgu-toilet-gray.webp",
        "stgu-toilet-black.webp",
        "stgu-toilet-chrome.webp",
    ],
    "cascata-oro-concealed-toilet": [
        *[f"cinematic-cascata-toilet-{i}.webp" for i in range(1, 5)],
        *[f"cinematic-cascata-chrome-toilet-{i}.webp" for i in range(1, 5)],
    ],
    "velato-concealed-toilet": [
        *[f"velato-toilet-brushed-rose-gold-{i}.webp" for i in range(1, 3)],
    ],
    "velato-concealed-basin": [
        *[f"velato-basin-brushed-rose-gold-{i}.webp" for i in range(1, 6)],
    ],
    "octagon-concealed-basin": [
        *[f"cinematic-octagon-basin-{i}.webp" for i in range(1, 5)],
    ],
    "st-122dg": [
        *[f"st122dg-brushed-gold-0{i}.webp" for i in range(1, 4)],
        *[f"st122dg-white-0{i}.webp" for i in range(1, 4)],
    ],
    "eclipse-flow-concealed-basin": [
        *[f"cinematic-eclipse-basin-black-{i}.webp" for i in range(1, 3)],
        *[f"cinematic-eclipse-basin-chrome-{i}.webp" for i in range(1, 3)],
    ],
    "lunaire-digital-blus-concealed-basin": [
        *[f"cinematic-lunaire-basin-gray-{i}.webp" for i in range(1, 5)],
        *[f"cinematic-lunaire-basin-chrome-{i}.webp" for i in range(1, 5)],
        *[f"cinematic-lunaire-basin-rose-gold-{i}.webp" for i in range(1, 5)],
        *[f"cinematic-lunaire-basin-white-{i}.webp" for i in range(1, 5)],
    ],
    "st-bl-concealed-basin": BASIN_M2YH,
    "st-gr-concealed-basin": BASIN_20019,
    "cascata-oro-chrome-concealed-basin": BASIN_222,
    "cascata-oro-concealed-basin": BASIN_AZ003,
    "cascata-oro-chrome-concealed-shower": CASCATA_CHROME,
    "cascata-oro-concealed-shower": CASCATA_GOLD,
    "st-gr-concealed-shower": STGR,
    "velato-concealed-shower": VELATO,
    "octagon-concealed-shower": OCTAGON,
    "eclipse-flow-concealed-shower": ECLIPSE,
    "lunaire-digital-blus-concealed-shower": LUNAIRE,
    "sphere-2-outlet-concealed-shower": SPHERE2,
    "cube-2-outlet-concealed-shower": CUBE2,
    "cube-3-outlet-concealed-shower": CUBE3,
}
# The running-water close-up has no replacement in the new batch.
RETAINED = {"st56570-brushed-gold-05.webp"}
RETIRED = {"velato-shower-brushed-rose-gold-7.webp", "stgr-basin-black-water.webp", "stgr-basin-chrome-water.webp"}
TAG = re.compile(r'<button\b[^>]*\bdata-gallery-src="/assets/([^"]+)"[^>]*>.*?</button>', re.S)
PHOTO_TAG = re.compile(r'<(?:img|button|source)\b[^>]+>', re.S)
SCHEMA = re.compile(r'(<script\b[^>]*\btype="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)
IMAGE_ENTRY = re.compile(r'<image:image\b[^>]*>.*?</image:image>', re.S)


def clean_schema(match):
    if not any(name in match[2] for name in RETIRED):
        return match[0]

    def clean(value):
        if isinstance(value, dict):
            return {k: clean(v) for k, v in value.items()}
        if isinstance(value, list):
            return [clean(v) for v in value if not (isinstance(v, str) and v.rsplit("/", 1)[-1] in RETIRED)]
        return value

    return match[1] + json.dumps(clean(json.loads(match[2])), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + match[3]


def publish_shower_photo_refresh(output):
    media = Path(__file__).with_name("shower-refresh-media")
    names = {name for photos in PRODUCT.values() for name in photos}
    names.difference_update(RETAINED)
    basin_finishes = {color: [f"str-basin-{key}-{i}.webp" for i in range(1, 6)]
                      for color, key in (("Gray", "gray"), ("Gold", "gold"),
                                         ("Rose Gold", "rose-gold"), ("Chrome", "chrome"))}
    names.update(name for photos in basin_finishes.values() for name in photos)
    aliases = {}
    for name in sorted(names):
        content = (media / name).read_bytes()
        if content[8:12] != b"WEBP":
            raise ValueError(f"Expected approved WebP photo: {name}")
        aliases[name] = asset(output, name, content).rsplit("/", 1)[-1]

    def set_dimensions(match):
        if not any(f"/assets/{name}" in match[0] for name in names):
            return match[0]
        updated = match[0]
        for side, pixels in (("width", "790"), ("height", "988")):
            updated = re.sub(rf'(?<=\s)((?:data-)?{side})="\d+"', lambda m: f'{m[1]}="{pixels}"', updated)
        return updated

    for page in output.rglob("*.html"):
        source = page.read_text(encoding="utf-8")
        if not any(n in source for n in names | RETIRED):
            continue
        updated = TAG.sub(lambda m: "" if m[1] in RETIRED else m[0], source)
        updated = SCHEMA.sub(clean_schema, updated)
        updated = PHOTO_TAG.sub(set_dimensions, updated)
        for old in RETIRED:
            if old in updated:
                raise ValueError(f"Retired product photo still referenced by {page.relative_to(output)}: {old}")
        if updated != source:
            page.write_text(updated, encoding="utf-8")
    sitemap = output / "sitemap.xml"
    original = sitemap.read_text(encoding="utf-8")
    updated = IMAGE_ENTRY.sub(lambda m: "" if any(name in m[0] for name in RETIRED) else m[0], original)
    if updated != original:
        sitemap.write_text(updated, encoding="utf-8")

    _publish_photo_aliases(output, aliases)
    for route, expected in PRODUCT.items():
        page = output / route / "index.html"
        html = page.read_text(encoding="utf-8")
        actual = TAG.findall(html)
        assert actual == [aliases.get(name, name) for name in expected], (route, actual)
        assert re.search(r'<div class="product-image"><img src="/assets/' + re.escape(aliases[expected[0]]) + r'"', html), route
    basin = (output / "st-r-concealed-basin" / "index.html").read_text(encoding="utf-8")
    for color, gallery in basin_finishes.items():
        photos = [m[1] for m in TAG.finditer(basin) if f'data-gallery-color="{color}"' in m[0]]
        if photos != [aliases[name] for name in gallery]:
            raise ValueError(f"S.T 10088 {color}: wrong gallery order or missing photos")
    return len(aliases)





