"""Publish the Android installer and its confirmation page."""

from shutil import copyfile

from home_showcase import asset

CONTACT = "/branches/#contact"
CONFIRM = "/downloads/android/"
APK = "/downloads/saad-store.apk"
SUPPORT_END = '<a class="support-whatsapp" href="https://wa.me/963937876093">راسلنا على واتساب</a>\n</div>'

ANDROID_ICON = """<svg width="32" height="32" viewBox="0 0 24 24" fill="#a4c639" aria-hidden="true" focusable="false">
  <path d="M17.6 9.48 19.44 6.3a.39.39 0 0 0-.68-.39l-1.87 3.24A11.4 11.4 0 0 0 12 8.07c-1.75 0-3.39.38-4.89 1.08L5.24 5.91a.39.39 0 1 0-.68.39L6.4 9.48A10.68 10.68 0 0 0 1 18.5h22a10.68 10.68 0 0 0-5.4-9.02ZM7 15.75a.92.92 0 1 1 0-1.84.92.92 0 0 1 0 1.84Zm10 0a.92.92 0 1 1 0-1.84.92.92 0 0 1 0 1.84Z"/>
</svg>"""


def confirmation_page(script):
    download_link = f'<a class="download" href="{APK}" download="saad-store.apk">تنزيل ملف التثبيت</a>'
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>تحميل متجر سعد للأندرويد</title>
<meta name="robots" content="noindex">
<style>
  :root {{ color-scheme: dark; font: 16px/1.6 system-ui, sans-serif; background: #171512; color: #f5ecdf; }}
  body {{ margin: 0; min-height: 100svh; display: grid; place-items: center; padding: 1rem; box-sizing: border-box; }}
  main {{ position: relative; width: min(100%, 24rem); box-sizing: border-box; text-align: center;
    border: 1px solid #9a7c50; border-radius: 1rem; background: #211d18; padding: 3rem 1.25rem 1.4rem; }}
  h1 {{ font-size: 1.32rem; margin-block: .45rem; }}
  p {{ color: #d3c7b6; margin-block: .45rem 1.1rem; }}
  a {{ color: inherit; }}
  a:focus-visible {{ outline: 2px solid #edc689; outline-offset: 3px; }}
  .close {{ position: absolute; inset-block-start: .45rem; inset-inline-end: .45rem; width: 44px; height: 44px;
    display: grid; place-items: center; font-size: 1.6rem; text-decoration: none; }}
  .download, .cancel {{ display: grid; place-items: center; min-height: 44px; box-sizing: border-box; }}
  .download {{ border-radius: .65rem; background: #ddbf8c; color: #201810; font-weight: 700; text-decoration: none; }}
  .cancel {{ margin-block-start: .4rem; }}
  [hidden] {{ display: none !important; }}
</style>
<script defer src="{script}"></script>
</head>
<body>
<main>
  <a class="close" href="{CONTACT}" aria-label="إغلاق والعودة إلى تواصل معنا">×</a>
  {ANDROID_ICON}
  <h1>تحميل متجر سعد للأندرويد</h1>
  <p id="device-note">ملف التثبيت مخصّص لأجهزة أندرويد.</p>
  <div id="android-download" hidden>{download_link}</div>
  <noscript>{download_link}</noscript>
  <a class="cancel" href="{CONTACT}">العودة إلى المتجر</a>
</main>
</body>
</html>
"""


def publish_android_download(output, apk):
    download = output / APK.lstrip("/")
    download.parent.mkdir(parents=True, exist_ok=True)
    copyfile(apk, download)

    script = asset(output, "android-device.js", """
const appleMobile = /iPhone|iPad|iPod/i.test(navigator.userAgent) ||
  (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
if (appleMobile) {
  document.getElementById('device-note').textContent =
    'ملف التثبيت للأندرويد فقط. يمكنك متابعة التسوق من المتجر.';
} else {
  document.getElementById('android-download').hidden = false;
}
""".encode("utf-8"))
    page = output / CONFIRM.strip("/") / "index.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(confirmation_page(script), encoding="utf-8")

    android_link = (
        f'<div style="margin:3.25rem 0 1rem;text-align:center">'
        f'<a href="{CONFIRM}" style="display:inline-grid;justify-items:center;gap:.45rem;'
        f'padding:.6rem 1rem;color:#edbf99;text-underline-offset:.2em">{ANDROID_ICON}'
        f'<span>تحميل تطبيق المتجر للأندرويد</span></a></div>'
    )
    for relative_path in ("index.html", "branches/index.html"):
        target = output / relative_path
        source = target.read_text(encoding="utf-8")
        if source.count(SUPPORT_END) != 1:
            raise ValueError(f"Expected one contact support block in {relative_path}")
        target.write_text(
            source.replace(SUPPORT_END, f"{SUPPORT_END}\n{android_link}", 1),
            encoding="utf-8",
        )
