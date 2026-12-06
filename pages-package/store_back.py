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
