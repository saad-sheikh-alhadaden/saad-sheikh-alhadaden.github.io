"""Publish accurate sitemap dates for verified catalog releases, without changing any page."""
from datetime import datetime
import re
from xml.etree import ElementTree as ET

NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
BASE = "https://saad1910.com"

# Use the confirmed UTC publication date, not the build time. Add a row only
# when the primary content, merchant details, or meaningful links changed.
# Leave undated entries with no reliable release date alone.
RELEASES = {
    "2026-12-13": ("sr-deck-kitchen-faucet", "sr-wall-kitchen-faucet", "kitchen-accessories",
                   "foldable-sink-drying-rack", "sink-fruit-vegetable-basket", "kitchen-cutting-board", "cup-washer",
                   "kitchen-3in1", "kitchen-mixers", "catalogue"),
    "2026-12-12": (
        "basin-mixers", "basin-mixers/short", "basin-mixers/tall",
        "tall-tasto", "basin-go-232b", "basin-go-232y", "basin-mil-333",
        "basin-mk", "basin-he", "basin-5109", "basin-ss-320",
        "morix", "elevate", "cabinet-a621",
        "clearance", "clearance-cube-bidet-mixer-chrome", "clearance-basin-2023ch",
        "clearance-tall-basin-le-satin", "kitchen-accessories", "gro-cube-kitchen-faucet",
    ),
    "2026-12-09": ("tecnica-lusso", "mixers", "shattaf-mixer", "bathroom-fittings", "milano-bidet-mixer"),
    "2026-12-08": (
        "antique-collection",
        "milano-antique-c008",
        "milano-antique-c007",
        "antique-wall-c901",
        "antique-wall-c902",
        "antique-toilet-c400",
        "antique-shattaf",
        "antique-angle-valve",
        "toki-basin-tap",
        "basin-c-037",
        "antique",
        "basin-antique-05",
        "basin-antique-06",
        "basin-antique-07",
        "basin-antique-01",
        "basin-antique-02",
        "basin-antique-03",
        "basin-antique-04",
        "antique-3in1-kitchen-mixer",
        "basin-cascade",
        "pop-up-basin-drain",
        "floor-toilet-st-607",
        "wall-toilet-antique-arabesque",
        "st-122dg",
        "clearance-antique-bath-bronze",
        "clearance-fn-91822h",
        "bathroom-fittings",
        "collections",
        "basin-mixers/short",
        "basin-mixers/tall",
        "basin-line",
        "basin-stilo",
        "basin-87911",
        "kitchen-mixers",
        "kitchen-accessories",
        "kitchen-arc",
        "kitchen-3in1",
        "pot-filler",
        "store-policy",
    ),
}


def install_catalog_lastmod(out):
    sitemap = out / "sitemap.xml"
    tree = ET.parse(sitemap)
    def tag(field):
        return f"{{{NS}}}{field}"
    entries = {item.findtext(tag("loc")): item for item in tree.getroot()}
    updates = {}
    for date, slugs in RELEASES.items():
        datetime.strptime(date, "%Y-%m-%d")
        for slug in slugs:
            if not re.fullmatch(r"[a-z0-9-]+(?:/[a-z0-9-]+)*", slug):
                raise ValueError(f"Non-canonical catalog path: {slug}")
            url = f"{BASE}/{slug}/"
            if url not in entries:
                raise ValueError(f"Verified catalog URL missing from sitemap: {url}")
            if not (out / slug / "index.html").is_file():
                raise ValueError(f"Verified catalog page missing from build: {url}")
            updates[url] = max(date, updates.get(url, date))
    for url, date in updates.items():
        item = entries[url]
        lastmod = item.find(tag("lastmod"))
        if lastmod is None:
            lastmod = ET.SubElement(item, tag("lastmod"))
        if not lastmod.text or lastmod.text < date:
            lastmod.text = date
    ET.register_namespace("", NS)
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    return len(updates)
