"""Add the JAVA MIX catalogue entry and reader to the storefront build."""

from shutil import copytree


def install_catalogue(output, package):
    homepage = output / "index.html"
    html = homepage.read_text(encoding="utf-8")
    heritage = html.index('<aside class="heritage-preview"')
    end = html.index("</aside>", heritage) + len("</aside>")
    entry = """<div class="catalogue-home"><a class="catalogue-entry" href="/catalogue/">
        <span class="catalogue-emblem" aria-hidden="true">
          <svg viewBox="0 0 48 48" width="38" height="38" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M24 13c-5-4-10-4-16-2v23c6-2 11-2 16 2 5-4 10-4 16-2V11c-6-2-11-2-16 2Zm0 0v23M13 17c3-.5 5 0 7 1m-7 5c3-.5 5 0 7 1m8-6c2-1 4-1.5 7-1m-7 7c2-1 4-1.5 7-1"/></svg>
        </span><strong>الكتالوج</strong>
      </a></div>"""
    style = """<style>
    .catalogue-home{display:grid;place-items:center;padding:24px 18px 18px}
    .catalogue-entry{display:inline-grid;justify-items:center;gap:8px;color:#f8eadd;text-decoration:none}
    .catalogue-emblem{display:grid;place-items:center;width:76px;aspect-ratio:1;border:1px solid #aa7758;border-radius:20px;background:radial-gradient(at 25% 0%,#483326,#201a16 66%);box-shadow:inset 0 0 0 4px #171310,0 6px 16px #0005;color:#e3ad83}
    .catalogue-entry:focus-visible{outline:2px solid #e3ad83;outline-offset:6px;border-radius:8px}
    </style>
    """
    html = html[:end] + entry + html[end:]
    homepage.write_text(
        html.replace("</head>", style + "</head>", 1),
        encoding="utf-8",
    )
    copytree(package / "catalogue", output / "catalogue", dirs_exist_ok=True)
