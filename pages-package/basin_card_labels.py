"""Small editorial overrides for storefront card titles only."""
import re

ROUTE = "/20-decorative-vessel-basin/"
CARD = re.compile(r'<a\b[^>]*\bhref="(?:https://saad1910\.com)?/20-decorative-vessel-basin/"[^>]*>.*?</a>', re.S)
OLD = '<strong>جرن <bdi lang="en" dir="ltr">20</bdi></strong>'
NEW = '<strong>جرن <bdi lang="en" dir="ltr">9491C</bdi></strong>'


def rename_vessel_9491c_card(output):
    revised_pages = set()

    def revise(card):
        html = card[0]
        if OLD not in html:
            return html
        if html.count(OLD) != 1:
            raise ValueError("Unexpected title count on vessel 9491C card")
        if "Size: 60 × 38 cm" not in html or "$180" not in html:
            raise ValueError("Unexpected vessel 9491C card specifications")
        revised_pages.add(path.relative_to(output).as_posix())
        return html.replace(OLD, NEW, 1)

    for path in output.rglob("index.html"):
        original = path.read_text(encoding="utf-8")
        revised = CARD.sub(revise, original)
        if revised != original:
            path.write_text(revised, encoding="utf-8")
    if "decorative-vessel-basins/index.html" not in revised_pages:
        raise ValueError("Missing vessel 9491C card from the decorative basins listing")
    return len(revised_pages)
