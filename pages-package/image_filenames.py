"""Publish clean storefront photo URLs while continuing to serve old links."""

import re
from shutil import copyfile
from urllib.parse import unquote
from html import unescape

from home_showcase import asset

DOCUMENT_EXTENSIONS = {".html", ".xml", ".json", ".webmanifest"}
SCRIPT_REFERENCE = re.compile(r'/assets/([^"/]+\.js)')
PHOTO_EXTENSIONS = {".webp", ".png", ".jpeg", ".jpg", ".avif"}


def publish_image_filenames(output):
    aliases = {}
    for original in (output / "assets").rglob("*&*"):
        if not original.is_file() or original.suffix.lower() not in PHOTO_EXTENSIONS:
            continue
        name = original.name.replace("&", "and")
        clean = original.with_name(name)
        if clean.exists() and clean.read_bytes() != original.read_bytes():
            raise ValueError(f"Conflicting image filenames: {original} and {clean}")
        if not clean.exists():
            copyfile(original, clean)
        aliases[original.name] = name
    _publish_photo_aliases(output, aliases)


def publish_versioned_photos(output, names):
    """Refresh selected photos without invalidating unrelated browser caches."""
    aliases = {}
    for name in names:
        original = output / "assets" / name
        aliases[name] = asset(output, name, original.read_bytes()).rsplit("/", 1)[-1]
    _publish_photo_aliases(output, aliases)


def _publish_photo_aliases(output, aliases):
    if not aliases:
        return

    photo_names = re.compile(
        "|".join(re.escape(name).replace(r"\&", "(?:&amp;|%26|&)") for name in sorted(aliases))
    )

    def replace_photos(source):
        return photo_names.sub(lambda m: aliases[unquote(unescape(m[0]))], source)

    documents = [page for page in output.rglob("*") if page.suffix in DOCUMENT_EXTENSIONS and page.is_file()]
    references = {name for page in documents for name in SCRIPT_REFERENCE.findall(page.read_text())}
    scripts = {}
    for name in sorted(references):
        path = output / "assets" / name
        source = path.read_text()
        updated = replace_photos(source)
        if source != updated:
            logical_name = re.sub(r"-[0-9a-f]{12}(?=\.js$)", "", name)
            scripts[name] = asset(output, logical_name, updated.encode())

    for page in documents:
        original = page.read_text()
        updated = SCRIPT_REFERENCE.sub(
            lambda m: scripts.get(m[1], m[0]), replace_photos(original)
        )
        if updated != original:
            page.write_text(updated)
