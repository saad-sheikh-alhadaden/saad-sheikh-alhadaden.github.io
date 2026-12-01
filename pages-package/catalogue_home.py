"""Add the JAVA MIX catalogue entry and reader to the storefront build."""

from shutil import copytree


def install_catalogue(output, package):
    homepage = output / "index.html"
    html = homepage.read_text(encoding="utf-8")
    marker = '<a class="top-ten-entry" href="#top-10">'
    entry = """<a class="catalogue-entry" href="/catalogue/">
        <svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 6C9 4 5 4 2.5 5.5V19c3-1.6 6.5-1.2 9.5.5 3-1.7 6.5-2.1 9.5-.5V5.5C19 4 15 4 12 6Zm0 0v13"/></svg>
        <strong>الكتالوج</strong><span aria-hidden="true">←</span>
      </a>
      """
    style = """<style>
    .catalogue-entry{display:flex;align-items:center;gap:12px;min-height:52px;margin:10px 0;padding:10px 15px;border:1px solid #b686644d;border-radius:12px;background:#28211d;color:#f8eadd;text-decoration:none}
    .catalogue-entry svg,.catalogue-entry span{color:#e6b38c}
    .catalogue-entry span{margin-inline-start:auto}
    .catalogue-entry:focus-visible{outline:2px solid #c18660;outline-offset:3px}
    </style>
    """
    if html.count(marker) < 1:
        raise ValueError("Missing homepage catalogue entry point.")
    homepage.write_text(
        html.replace(marker, entry + marker, 1).replace("</head>", style + "</head>", 1),
        encoding="utf-8",
    )
    copytree(package / "catalogue", output / "catalogue", dirs_exist_ok=True)
