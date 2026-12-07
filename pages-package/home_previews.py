"""Publish size-matched derivatives for two homepage previews only."""
from pathlib import Path
import re

from home_showcase import asset

SOURCE = Path(__file__).with_name("home-preview")


def publish_home_previews(output):
    page = output / "index.html"
    markup = page.read_text(encoding="utf-8")

    def add_preview(key, widths, klass, sizes, picture=False):
        nonlocal markup
        variants = []
        for width in widths:
            name = f"{key}-{width}w.webp"
            url = asset(output, f"home-preview-{name}", (SOURCE / name).read_bytes())
            variants.append(f"{url} {width}w")
        attrs = f'srcset="{", ".join(variants)}" sizes="{sizes}"'
        needle = rf'<img class="{klass}"\s[^>]*>'
        def replace(match):
            original = match[0]
            if picture:
                # The photo viewer clones the standalone img, not the picture.
                # It therefore opens the unchanged full-size JPEG from img.src.
                return f'<picture><source type="image/webp" {attrs}>{original}</picture>'
            return f'{original[:-1]} {attrs}>'
        markup, count = re.subn(needle, replace, markup)
        if count != 1:
            raise ValueError(f"Expected exactly one homepage {key} preview, got {count}")

    add_preview("majed", (128, 160, 240, 320, 480), "heritage-original-portrait",
                "(max-width: 490px) calc((100vw - 36px) / 2.9), 157px", picture=True)
    add_preview("clearance", (64, 88, 128, 176, 256), "saad-clearance-teaser__photo",
                "auto, (max-width: 490px) clamp(54px, calc((100vw - 66px) * .19), 82px), 82px")
    page.write_text(markup, encoding="utf-8")
