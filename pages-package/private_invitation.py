"""Publish the private invitation UI and the canonical quote price catalog."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from home_showcase import asset
from stock_availability import CATALOG, OUT_OF_STOCK

MEDIA = Path(__file__).with_name("private-invitation")
ENVELOPE = '<svg aria-hidden="true" viewBox="0 0 24 18" fill="none" stroke="currentColor" stroke-width="1.3"><rect x="1" y="1" width="22" height="16" rx="3"/><path d="m2 3 10 8L22 3"/></svg>'
ROW = f'''<div class="saad-invite" data-saad-invite dir="rtl">
  <span class="saad-invite-label">{ENVELOPE}<span data-invite-status>دعوة خاصة من SAAD</span></span>
  <button type="button" aria-haspopup="dialog" aria-controls="saad-invitation-panel">تفعيل الكود</button>
</div>'''
DIALOG = '''<dialog class="saad-invitation-panel" id="saad-invitation-panel" dir="rtl" aria-labelledby="saad-invite-title">
  <header><span>دعوة خاصة من SAAD</span><button type="button" data-invite-close aria-label="إغلاق">×</button></header>
  <h2 id="saad-invite-title">أدخل رمز دعوتك</h2>
  <p>بعد التفعيل بتشوف أسعارك الخاصة وأنت عم تتصفّح.</p>
  <form>
    <input name="code" type="text" placeholder="رمز الدعوة" aria-label="رمز الدعوة" maxlength="64" required spellcheck="false" autocapitalize="off" autocomplete="off">
    <span role="status" data-invite-message></span>
    <button type="submit">تفعيل الحسم</button>
    <button type="button" data-invite-remove hidden>إلغاء تفعيل الدعوة</button>
  </form>
</dialog>'''


def publish_private_invitation(output):
    home = output / "index.html"
    markup = home.read_text(encoding="utf-8")
    main_url, = set(CATALOG.findall(markup))
    main_path = output / main_url[1:]
    prices = json.loads(subprocess.check_output(
        ["node", str(MEDIA / "catalog.cjs"), str(main_path)], encoding="utf-8"))
    catalog = json.dumps({"catalog": prices, "stock": OUT_OF_STOCK}, ensure_ascii=False, separators=(",", ":"))
    (output / "invitation-price-catalog.json").write_text(catalog, encoding="utf-8")
    css = asset(output, "saad-invitation.css", (MEDIA / "style.css").read_bytes())
    script = asset(output, "saad-invitation.js", (MEDIA / "session.js").read_bytes())
    for page in output.rglob("index.html"):
        doc = page.read_text(encoding="utf-8")
        if not re.search(r'<link rel="stylesheet" href="/assets/holiday-offer-[a-f0-9]+\.css">', doc):
            continue
        addon = f'<script defer src="{script}"></script>'
        if page == home:
            addon = f'<link rel="stylesheet" href="{css}">' + addon
            review = r'(<section\b[^>]*\bid="store-experience"[^>]*>.*?</section>)'
            doc,n = re.subn(review, lambda m: m[1]+"\n"+ROW, doc, count=1, flags=re.S)
            if n != 1:
                raise ValueError("Missing homepage review card before the invitation")
            doc = doc.replace("</body>", DIALOG + "\n</body>", 1)
        doc = doc.replace("</title>", "</title>\n" + addon, 1)
        page.write_text(doc, encoding="utf-8")
