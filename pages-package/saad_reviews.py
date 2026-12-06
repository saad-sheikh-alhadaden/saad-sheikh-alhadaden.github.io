"""Install the scoped homepage reviews card and standalone review pages."""
from hashlib import sha256
from pathlib import Path
import re
from shutil import copyfile

def install_reviews(out: Path, package: Path) -> None:
    src = package / "store-review"
    assets = out / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    links = {}
    for ident, ext in (("css", "css"), ("js", "js")):
        data = (src / f"review.{ext}").read_bytes()
        name = f"saad-store-review-{sha256(data).hexdigest()[:12]}.{ext}"
        (assets / name).write_bytes(data)
        links[ident] = f"/assets/{name}"
    for source in src.glob("plex-*.woff2"):
        copyfile(source, assets / source.name)
    if (src / "OFL.txt").is_file():
        copyfile(src / "OFL.txt", assets / "saad-review-font-license.txt")
    def render(name: str) -> str:
        value = (src / name).read_text(encoding="utf-8")
        return value.replace("__REVIEW_CSS__", links["css"]).replace("__REVIEW_JS__", links["js"])
    home = out / "index.html"
    html = home.read_text(encoding="utf-8")
    catalogue = re.compile(r'<section class="catalogue-home"[^>]*>.*?</section>', re.S)
    matches = list(catalogue.finditer(html))
    if len(matches) != 1 or html.count('</head>') != 1:
        raise ValueError("Homepage reviews insertion point is not unique")
    pos = matches[0].end() - len('</section>')
    html = html[:pos] + render("home.html") + html[pos:]
    html = html.replace('</head>', f'<link rel="stylesheet" href="{links["css"]}">\n<script src="{links["js"]}" defer></script>\n</head>', 1)
    home.write_text(html, encoding="utf-8")
    for route, name in (("store-review", "customer.html"), ("admin/store-reviews", "admin.html")):
        dest = out / route / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(name), encoding="utf-8")
    with (out / "_headers").open("a", encoding="utf-8") as file:
        for path in ("/store-review/", "/admin/store-reviews/"):
            file.write(f"\n{path}\n  X-Robots-Tag: noindex, nofollow\n  Cache-Control: no-cache\n  Referrer-Policy: no-referrer\n")
