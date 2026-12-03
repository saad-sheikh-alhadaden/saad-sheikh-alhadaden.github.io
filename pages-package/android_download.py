"""Publish the Android installer and its storefront link."""

from shutil import copyfile


def publish_android_download(output, apk):
    download = output / "downloads" / "saad-store.apk"
    download.parent.mkdir(parents=True, exist_ok=True)
    copyfile(apk, download)

    home = output / "index.html"
    page = home.read_text(encoding="utf-8")
    top_ten = '<a class="top-ten-entry" href="#top-10">'
    home_start = page.index('<section id="home">')
    position = page.index(top_ten, home_start)
    link = (
        '<a class="action" href="/downloads/saad-store.apk" download="saad-store.apk" '
        'style="width:max-content;max-width:100%;margin:12px auto 16px;padding:0 20px;'
        'background:transparent;color:var(--gold)">تحميل للأندرويد</a>\n      '
    )
    home.write_text(page[:position] + link + page[position:], encoding="utf-8")
