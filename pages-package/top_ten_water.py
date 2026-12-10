"""Install the approved Top 10 water artwork at the two existing entry links."""
from pathlib import Path
import re

from home_showcase import asset

SOURCE = Path(__file__).with_name("top-ten-water")
ENTRY = re.compile(r'(<a class="top-ten-entry"[^>]*>)(.*?)(</a>)', re.S)
ARROW = ('<svg class="top-water-arrow" aria-hidden="true" focusable="false" viewBox="0 0 24 24">'
         '<path d="M17 12H6m5-5-5 5 5 5" fill="none" stroke="currentColor" stroke-width="1.15" '
         'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def install_top_ten_water(output):
    poster = asset(output, "top-ten-water.webp", (SOURCE / "water.webp").read_bytes())
    motion = asset(output, "top-ten-water.gif", (SOURCE / "water.gif").read_bytes())
    font = asset(output, "top-ten-water-serif.woff", (SOURCE / "serif.woff").read_bytes())
    style = asset(output, "top-ten-water.css",
                  (SOURCE / "water.css").read_text(encoding="utf-8").replace("__TITLE_FONT__", font).encode("utf-8"))
    script = asset(output, "top-ten-water.js", (SOURCE / "water.js").read_bytes())
    art = (
        f'<img class="top-water-art" src="{poster}" data-water-motion="{motion}" '
        'alt="" aria-hidden="true" width="708" height="150" loading="lazy" decoding="async">'
        '<span class="top-water-title" dir="ltr" lang="en" aria-hidden="true">TOP 10</span>' + ARROW
    )
    for relative, section_id, link in (("index.html", "home", "#top-10"),
                                       ("collections/index.html", "collections", "/#top-10")):
        path = output / relative
        doc = path.read_text(encoding="utf-8")

        def replace_entry(match):
            start = match[1]
            if f'href="{link}"' not in start or "aria-label=" in start:
                raise ValueError(f"Unexpected Top 10 entry link or label in {relative}")
            start = start.replace('class="top-ten-entry"', 'class="top-ten-entry top-water-entry"', 1)
            label = ' aria-label="TOP 10، أفخم موديلات SAAD"'
            return (start[:-1] + label + '>'
                    '<div class="top-water-measure" aria-hidden="true">' + match[2] + '</div>'
                    + art + match[3])

        section_pattern = re.compile(rf'<section\b[^>]*\bid="{section_id}"[^>]*>.*?</section>', re.S)
        section, = section_pattern.finditer(doc)
        updated, count = ENTRY.subn(replace_entry, section[0])
        changed = doc[:section.start()] + updated + doc[section.end():]
        if count != 1 or changed.count("</head>") != 1:
            raise ValueError(f"Expected exactly one Top 10 card and head in {relative}")
        tags = f'<link rel="stylesheet" href="{style}">\n<script defer src="{script}"></script>\n'
        path.write_text(changed.replace("</head>", tags + "</head>", 1), encoding="utf-8")
