"""Install the catalogue showcase, reader, and exhibition logos."""

from base64 import b64encode
from hashlib import sha256
import json
import re
from shutil import copyfile, copytree

from kitchen_finish_grids import KitchenFinishGrids


def install_catalogue(output, package):
    homepage = output / "index.html"
    html = homepage.read_text(encoding="utf-8")
    guarantee = html.index('<aside class="golden-guarantee"')
    end = html.index("</aside>", guarantee) + len("</aside>")
    entry = """<section class="catalogue-home" aria-labelledby="catalogue-home-title">
      <a class="catalogue-entry" href="/catalogue/">
        <div class="catalogue-home-copy">
          <h2 id="catalogue-home-title">كتالوجات <bdi>SAAD</bdi></h2>
          <span>تصفّح الإصدارات</span>
        </div>
        <div class="catalogue-home-covers" aria-hidden="true">
          <img src="/catalogue/smart-shower-collection/1.webp" width="744" height="930" loading="lazy" decoding="async" alt="">
          <img src="/catalogue/pages/1.webp" width="744" height="930" loading="lazy" decoding="async" alt="">
        </div>
      </a>
    </section>"""
    style = """<style>
    #home .latest-release h2,#home .block:has(> .collection-groups) > h2{color:#e4aa80}
    #home .home-exhibitions > h2{color:#e4aa80}
    #home .heritage-preview{margin-block:28px 0}
    #home .golden-guarantee small{display:block;max-width:48ch;margin-inline:auto;line-height:1.75}
    .catalogue-home{margin:clamp(42px,8vw,64px) 18px 26px}
    .catalogue-entry{display:grid;grid-template-columns:1fr 1fr;align-items:center;min-height:188px;overflow:hidden;padding:18px;border-radius:18px;background:radial-gradient(ellipse at 28% 60%,#38291f,transparent 74%);color:#f8eadd;text-decoration:none}
    .catalogue-home-copy h2{margin:0 0 9px;font-size:clamp(20px,5.5vw,36px);font-weight:550}
    .catalogue-home-copy span{color:#e6b991;text-decoration:underline;text-underline-offset:5px;font-size:14px}
    .catalogue-home-covers{display:grid;place-items:center;direction:ltr}
    .catalogue-home-covers img{grid-area:1/1;width:54%;max-width:123px;height:auto;box-shadow:2px 6px 15px #080604bb}
    .catalogue-home-covers img:first-child{transform:translateX(-22%) rotate(-12deg)}
    .catalogue-home-covers img:last-child{transform:translateX(19%) rotate(9deg)}
    .catalogue-entry:focus-visible{outline:2px solid #e3ad83;outline-offset:4px}
    #home .exhibition-cards a{background:none;border:0;padding:8px 3px;box-shadow:none}
    #home .exhibition-cards .exhibition-logo{display:grid;place-items:center;width:min(100%,108px);height:84px;margin:auto auto 8px;border-radius:5px;overflow:hidden}
    #home .exhibition-logo img{display:block;max-width:100%;max-height:100%;object-fit:contain}
    #home .exhibition-logo.build-logo{background:#fff}
    #home .exhibition-logo.project-logo{background:#07548b}
    </style>
    """
    snapshot = package / "store-visits.json"
    if snapshot.is_file():
        report = json.loads(snapshot.read_text(encoding="utf-8"))
        sessions = report["sessions"]
        if type(sessions) is not int or sessions < 0 or report["measurement_id"] != "G-D7697DTJDB":
            raise ValueError("Invalid store Analytics session total")
        counter = (
            '<div class="store-visits" style="text-align:center;margin:24px auto;color:#e3c698">'
            f'<bdi dir="ltr" style="font:24px Georgia,serif">{sessions:,}</bdi>'
            '<small style="display:block;color:#e7dfd1">زيارات المتجر</small></div>'
        )
        entry = counter + entry
    html = html[:end] + entry + html[end:]
    for slug, title, year, logo in (
        ("syria-build", "Syria Build", "2025", "build"),
        ("project-syria", "Project Syria", "2026", "project"),
    ):
        marker = f'<a href="/exhibitions/{slug}-{year}/"><span lang="en" dir="ltr">{title}</span>'
        replacement = (
            f'<a href="/exhibitions/{slug}-{year}/">'
            f'<span class="exhibition-logo {logo}-logo"><img src="/catalogue/{slug}-logo.webp" '
            f'width="108" height="84" loading="lazy" decoding="async" alt=""></span>'
            f'<span lang="en" dir="ltr">{title}</span>'
        )
        if marker not in html:
            raise ValueError(f"Missing exhibition link: {slug}")
        html = html.replace(marker, replacement, 1)
    homepage.write_text(html.replace("</head>", style + "</head>", 1), encoding="utf-8")
    # Store category URLs can each contain a generated copy of the collection cards.
    for page in output.rglob("index.html"):
        source = page.read_text(encoding="utf-8")
        updated = source
        # Keep every collection catalogue in the approved reader and preserve same-tab closing.
        for filename, edition, label in (
            ("java-mix-2027.pdf", "java", "اقرأ الكتالوج"),
            ("smart-shower.pdf", "shower", "اقرأ الكتالوج"),
            ("saad-encastre.pdf", "encastre", "فتح الكتالوج PDF"),
            ("bathroom-accessory.pdf", "accessories", "فتح الكتالوج PDF"),
        ):
            new = f'href="/catalogue/read?edition={edition}">{label}</a>'
            for prefix in ("catalogs/", "/catalogs/"):
                old = f'href="{prefix}{filename}" target="_blank" rel="noopener">فتح الكتالوج PDF</a>'
                updated = updated.replace(old, new)
        if updated != source:
            page.write_text(updated, encoding="utf-8")
    catalogue = output / "catalogue"
    copytree(package / "catalogue", catalogue, dirs_exist_ok=True)
    kitchen_finish_grids = KitchenFinishGrids(package)
    kitchen_finish_grids.install_reader(catalogue)
    # Reuse the storefront's loading emblem and orbit inside the catalogue.
    showcase = package / "showcase"
    emblem = b64encode((showcase / "saad-copper.webp").read_bytes()).decode()
    loading_style = (showcase / "loading.css").read_text(encoding="utf-8").replace("COPPER_EMBLEM", emblem)
    loading_style = loading_style.replace("html[data-store-loading]", ".catalogue-loading")
    reader_style = catalogue / "fullscreen-book.css"
    reader_style.write_text(loading_style + reader_style.read_text(encoding="utf-8"), encoding="utf-8")

    # New asset paths refresh caches that ignore query-string versions.
    asset_urls = {}
    for name in ("edition-links.js", "fullscreen-book.js", "catalogue-download.js", "fullscreen-book.css"):
        asset = catalogue / name
        fingerprint = sha256(asset.read_bytes()).hexdigest()[:12]
        versioned = f"{asset.stem}-{fingerprint}{asset.suffix}"
        copyfile(asset, catalogue / versioned)
        asset_urls[name] = versioned
    for name in ("index.html", "read.html"):
        entry = catalogue / name
        page = entry.read_text(encoding="utf-8")
        page = page.replace('SAAD-Encastre-Collection.pdf" download=', 'SAAD-Encastre-Collection.pdf?v=st47454" download=')
        page = page.replace("SAAD-Kitchen-Collection.pdf?v=finishes", "SAAD-Kitchen-Collection.pdf?v=all-mixer-colors")
        for asset, versioned in asset_urls.items():
            page, count = re.subn(rf'(src|href)="{re.escape(asset)}(?:\?[^"]*)?"',
                                  lambda match: f'{match[1]}="{versioned}"', page)
            if count != 1:
                raise ValueError(f"Expected one {asset} reference in {name}")
        entry.write_text(page, encoding="utf-8")
    # The PDF increment updates the closing-page background while preserving links and text.
    closing_pdf = output / "catalogue" / "JAVA-MIX-Catalogue-Closing.pdf"
    original_pdf = closing_pdf.read_bytes()
    if sha256(original_pdf).hexdigest() != "b6f5e366b59a9f3cfed9637e3f8a63882c0cbea7780f9c4855c1d0bf7c3d194f":
        raise ValueError("The closing-page PDF increment requires its original PDF")
    increment = (package / "catalogue-closing-charcoal.pdf-tail").read_bytes()
    closing_pdf.with_name("JAVA-MIX-Catalogue-Charcoal.pdf").write_bytes(original_pdf + increment)
    downloads = output / "catalogue" / "downloads"
    downloads.mkdir(exist_ok=True)
    copyfile(closing_pdf.with_name("JAVA-MIX-Catalogue-Charcoal.pdf"), downloads / "SAAD-JAVA-MIX.pdf")
    copyfile(output / "catalogs" / "smart-shower.pdf", downloads / "SAAD-Smart-Shower-Collection.pdf")

    # Keep the approved PDF byte-for-byte; source parts avoid upload transport limits.
    kitchen_parts = package / "kitchen-collection-pdf"
    kitchen_pdf = b"".join((kitchen_parts / f"approved.part{i}").read_bytes() for i in range(6))
    if sha256(kitchen_pdf).hexdigest() != "9ad10f8c5f01a2a4ba9979be70dec821997b52c4eba8f4a77581778e0ea73f7b":
        raise ValueError("The approved Kitchen Collection PDF did not pass its integrity check")
    kitchen_pdf += (package / "kitchen-collection-pdf" / "arc-gray.pdf-tail").read_bytes()
    if sha256(kitchen_pdf).hexdigest() != "8620f0200389f2ca9c6e41bf6165e3092232079f2dee4c9d25b5e76cf539b135":
        raise ValueError("The Arc edition of Kitchen Collection did not pass its integrity check")
    (downloads / "SAAD-Kitchen-Collection.pdf").write_bytes(kitchen_finish_grids.pdf(kitchen_pdf))

    # Assemble the approved Encastre PDF byte-for-byte before publishing.
    encastre_parts = package / "encastre-collection-pdf"
    encastre_pdf = b"".join((encastre_parts / f"approved.part{i:02}").read_bytes() for i in range(16))
    if sha256(encastre_pdf).hexdigest() != "9758793c47286949135585eb52712f514d659f4a1cf0c2881c2e1b3c7de9e2c0":
        raise ValueError("The approved Encastre Collection PDF did not pass its integrity check")
    encastre_pdf += (encastre_parts / "gray-set-page7.pdf-tail").read_bytes()
    if sha256(encastre_pdf).hexdigest() != "09b991598077b3260f582d5d2a5e8cf18b709f61bc0b0b0beccc7be4dfc2c4c9":
        raise ValueError("The corrected ENCASTRE PDF did not pass its integrity check")
    (downloads / "SAAD-Encastre-Collection.pdf").write_bytes(encastre_pdf)

    # Assemble the exact approved Jacuzzi edition from transport-sized source parts.
    jacuzzi_parts = package / "jacuzzi-collection-pdf"
    jacuzzi_pdf = b"".join((jacuzzi_parts / f"approved.part{i:02}").read_bytes() for i in range(8))
    if sha256(jacuzzi_pdf).hexdigest() != "978de72588408995b4247c8f107e2357234c5aac87245f0a1a1e53aac2c41bd6":
        raise ValueError("The approved Jacuzzi Collection PDF did not pass its integrity check")
    (downloads / "SAAD-Jacuzzi-Collection.pdf").write_bytes(jacuzzi_pdf)
