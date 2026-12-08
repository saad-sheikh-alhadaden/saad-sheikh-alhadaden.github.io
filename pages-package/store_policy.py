"""Publish the approved storefront policy, without changing checkout behavior."""

import re
from pathlib import Path
from xml.etree import ElementTree as ET

from home_showcase import asset

SOURCE = Path(__file__).with_name("store-policy")
ROUTE = "/store-policy/"
BASE = "https://saad1910.com"
ORDER_BUTTON = '<button type="button" class="action" id="send-order"'
INVITATION = re.compile(r'<div class="saad-invite" data-saad-invite\b[^>]*>.*?</div>', re.S)
MARK = re.compile(r'/assets/saad-copper-mark-[a-f0-9]+\.webp')
CART_LINK = (
    '<p class="saad-policy-link saad-policy-link-cart">'
    f'<a href="{ROUTE}" target="_blank" rel="noopener" '
    'aria-label="سياسة المتجر، يفتح في تبويب جديد">سياسة المتجر</a></p>'
)
HOME_LINK = (
    '<footer class="saad-policy-link saad-policy-link-home">'
    f'<a href="{ROUTE}">سياسة المتجر</a></footer>'
)


def publish_store_policy(output):
    """Include the link on the homepage and all storefront checkout screens."""
    page = output / "store-policy" / "index.html"
    homepage = output / "index.html"
    home = homepage.read_text(encoding="utf-8")
    mark, = set(MARK.findall(home))
    css = asset(output, "store-policy.css", (SOURCE / "style.css").read_bytes())
    tag = f'<link rel="stylesheet" href="{css}">'
    checkouts = 0

    for source in output.rglob("index.html"):
        doc = home if source == homepage else source.read_text(encoding="utf-8")
        if source == homepage:
            doc, count = INVITATION.subn(lambda m: m[0] + "\n" + HOME_LINK, doc)
            if count != 1:
                raise ValueError("Missing or repeated invitation before homepage policy link")
        has_checkout = 'id="cart"' in doc and ORDER_BUTTON in doc
        if has_checkout:
            if doc.count(ORDER_BUTTON) != 1:
                raise ValueError(f"Repeated order button in {source}")
            doc = doc.replace(ORDER_BUTTON, CART_LINK + "\n" + ORDER_BUTTON, 1)
            checkouts += 1
        if source == homepage or has_checkout:
            if "</head>" in doc:
                doc = doc.replace("</head>", tag + "\n</head>", 1)
            elif "</title>" in doc:
                doc = doc.replace("</title>", "</title>\n" + tag, 1)
            else:
                raise ValueError(f"Missing metadata before policy CSS in {source}")
            source.write_text(doc, encoding="utf-8")
    if not checkouts:
        raise ValueError("No checkout screens received a policy link")

    page.parent.mkdir()
    template = (SOURCE / "index.html").read_text(encoding="utf-8")
    page.write_text(template.replace("{{POLICY_STYLE}}", css).replace("{{SAAD_MARK}}", mark), encoding="utf-8")
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("", ns)
    sitemap = output / "sitemap.xml"
    tree = ET.parse(sitemap)
    loc = f"{{{ns}}}loc"
    if all(node.text != BASE + ROUTE for node in tree.getroot().iter(loc)):
        ET.SubElement(ET.SubElement(tree.getroot(), f"{{{ns}}}url"), loc).text = BASE + ROUTE
        tree.write(sitemap, encoding="utf-8", xml_declaration=True)
