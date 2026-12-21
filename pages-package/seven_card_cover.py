"""Replace only the exterior SEVEN card image after stock and gallery rules."""
from pathlib import Path
import re

from card_only_cover import set_attrs
from home_showcase import asset

SOURCE = Path(__file__).with_name("seven-media") / "seven-card-cover.webp"
CARD = re.compile(r'<a\b[^>]*\bhref="(?:https://saad1910\.com)?/seven/(?:[?#][^"]*)?"[^>]*>.*?</a>', re.S)
CARD_IMAGE = re.compile(r'<img\b[^>]*\b(?:src|data-deferred-card-src)="/assets/seven-(?:cover|gray)\.webp"[^>]*>')


def install_seven_card_cover(output):
    cover = asset(output, SOURCE.name, SOURCE.read_bytes())
    changed = set()

    def update_card(card):
        def replace(m):
            tag = m[0]
            key = "data-deferred-card-src" if "data-deferred-card-src=" in tag else "src"
            return set_attrs(tag, {key: cover, "width": 790, "height": 988,
                                   "alt": "غلاف خلاط مغسلة 7 SEVEN"}, ("srcset", "sizes"))

        html, count = CARD_IMAGE.subn(replace, card[0])
        if count:
            changed.add(path.relative_to(output).as_posix())
            html = re.sub(r'<source\b[^>]*>', '', html)
        return html

    for path in output.rglob("index.html"):
        original = path.read_text(encoding="utf-8")
        revised = CARD.sub(update_card, original)
        if revised != original:
            path.write_text(revised, encoding="utf-8")
    if not {"index.html", "mixers/index.html"} <= changed:
        raise ValueError(f"Missing SEVEN exterior cards from storefront: {changed}")
    return len(changed)
