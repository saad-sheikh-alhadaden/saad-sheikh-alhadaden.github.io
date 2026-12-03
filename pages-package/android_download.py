"""Publish the Android installer and link it from the contact section."""

from shutil import copyfile


def publish_android_download(output, apk):
    download = output / "downloads" / "saad-store.apk"
    download.parent.mkdir(parents=True, exist_ok=True)
    copyfile(apk, download)

    support_link = '<a class="support-whatsapp" href="https://wa.me/963937876093">راسلنا على واتساب</a>'
    android_link = (
        '<a href="/downloads/saad-store.apk" download="saad-store.apk">'
        'تحميل تطبيق المتجر للأندرويد</a>'
    )
    for relative_path in ("index.html", "branches/index.html"):
        target = output / relative_path
        page = target.read_text(encoding="utf-8")
        if page.count(support_link) != 1:
            raise ValueError(f"Expected one contact support link in {relative_path}")
        target.write_text(
            page.replace(support_link, f"{support_link}\n  {android_link}", 1),
            encoding="utf-8",
        )
