"""Install one return-history handler on every generated storefront header."""
from pathlib import Path
import re
from home_showcase import asset

BACK = re.compile(r'<a\b[^>]*\bid="back"[^>]*>')

def install_store_back(output):
    source = Path(__file__).with_suffix(".js").read_bytes()
    script = asset(output, "store-back.js", source)
    tag = f'<script defer src="{script}"></script>\n'
    count = 0
    for target in output.rglob("index.html"):
        document = target.read_text()
        page = target.relative_to(output).as_posix()
        if page == "catalogue/index.html":
            document = document.replace('<a class="back" ', '<a class="back" data-store-return ', 1)
        elif page == "downloads/android/index.html":
            for name in ("close", "cancel"):
                document = document.replace(f'<a class="{name}" ', f'<a class="{name}" data-store-return ', 1)
        elif not BACK.search(document):
            continue
        before, end_body, after = document.rpartition("</body>")
        target.write_text(before + tag + end_body + after if end_body else document + tag)
        count += 1
    print(f"Installed browsing-history return on {count} storefront pages.")


def expose_store_back(output):
    """Provide an actual fallback link before scripts restore the browsing path."""
    import json
    from html import escape, unescape
    from urllib.parse import urlsplit

    complete = re.compile(r'<a\b[^>]*\bid="back"[^>]*>.*?</a>', re.S)
    section = re.compile(r'<section\b[^>]*\bid="([^"]+)"[^>]*>.*?</section>', re.S)
    category = re.compile(r'<p class="category">\s*<a\b[^>]*href="([^"]+)"')
    schemas = re.compile(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', re.S)
    guides = {"bathroom-fixtures-damascus", "kitchen-mixers-damascus"}
    filename = asset(output, "store-back.js", Path(__file__).with_suffix(".js").read_bytes())
    changed = 0
    for target in output.rglob("index.html"):
        folder = target.parent.relative_to(output).as_posix()
        if folder in {".", "order-invoice"} or folder.startswith("admin/"):
            continue
        html = target.read_text(encoding="utf-8")
        if folder in guides:
            old = '<a href="/#collections">المجموعات</a>'
            if html.count(old) != 1:
                raise ValueError(f"Unexpected guide return link: {folder}")
            html = html.replace(old, '<a data-store-return href="/collections/" aria-label="العودة للمجموعات">رجوع</a>', 1)
            html = html.replace("</body>", f'<script defer src="{filename}"></script>\n</body>', 1)
            target.write_text(html, encoding="utf-8")
            changed += 1
            continue
        control = complete.search(html)
        if not control:
            continue
        opening, copy = control[0].split(">", 1)
        if not re.search(r"\s+hidden(?:[\s=/>]|$)", opening):
            continue
        path = "/" + folder + "/"
        actual_screen = re.search(r'<html\b[^>]*\bdata-screen="([^"]+)"', html)
        card = next((s for s in section.finditer(html) if actual_screen and s[1] == actual_screen[1]), None)

        def safe(value):
            if not value:
                return None
            try:
                uri = urlsplit(unescape(value))
            except ValueError:
                return None
            if uri.netloc not in {"", "saad1910.com", "www.saad1910.com"} or uri.scheme not in {"", "https"}:
                return None
            if not re.fullmatch(r"/(?:[a-z0-9-]+/)*", uri.path) or uri.path == path:
                return None
            if not (output / uri.path.lstrip("/") / "index.html").is_file():
                return None
            return uri.path + ("?" + uri.query if uri.query else "") + ("#" + uri.fragment if uri.fragment else "")

        href = re.search(r'\bhref="([^"]+)"', opening)
        fallback = safe(href[1]) if href else None
        cat = category.search(card[0]) if card else None
        if fallback in {None, "/", "/#home"} and cat:
            fallback = safe(cat[1]) or fallback
        if fallback in {None, "/", "/#home"}:
            for marker in schemas.finditer(html):
                data = json.loads(marker[1])
                if isinstance(data, dict) and data.get("@type") == "BreadcrumbList":
                    items = data.get("itemListElement", [])
                    if len(items) >= 3:
                        prev = safe(items[-2].get("item"))
                        if prev:
                            fallback = prev
                            break
        if fallback in {None, "/", "/#home"} and "/" in folder:
            fallback = safe("/" + folder.rsplit("/", 1)[0] + "/") or fallback
        fallback = fallback or "/collections/"
        opening = re.sub(r'\s+hidden(?:="[^"]*")?(?=\s|$)', '', opening, count=1)
        opening = re.sub(r'\bhref="[^"]+"', f'href="{escape(fallback, quote=True)}"', opening, count=1)
        if fallback not in {"/", "/#home"}:
            opening = re.sub(r'\baria-label="العودة للرئيسية"', 'aria-label="العودة للقسم السابق"', opening)
        if copy.strip() == "›</a>":
            copy = "رجوع</a>"
        result = html[:control.start()] + opening + ">" + copy + html[control.end():]
        target.write_text(result, encoding="utf-8")
        changed += 1
    print(f"Made {changed} storefront return links available at first paint.")
