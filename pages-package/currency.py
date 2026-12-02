"""Add cart currency display and publish the store owner's confirmed rate setting."""
from hashlib import sha256
import json
from pathlib import Path
import re

SOURCE = Path(__file__).parent / "exchange"
CART_CONTROLS = """<div id="cart-currency"><label>عرض الأسعار
<select aria-label="عملة عرض الأسعار"><option value="usd">الدولار الأميركي</option><option value="syp">الليرة السورية الجديدة</option></select></label>
<small>الليرة للعرض. ملخّص الطلب والمحاسبة بالدولار الأميركي.</small><small role="status" aria-live="polite"></small>
<a href="https://liraty.com/" target="_blank" rel="noreferrer" hidden>المصدر · ليرتي</a>
<button type="button" hidden>إعادة المحاولة</button></div>"""


def current_setting(directory):
    versions = sorted(p for p in directory.glob("*.txt") if re.fullmatch(r"\d{8}\.txt", p.name))
    latest = versions[-1]
    value = latest.read_text().strip()
    revision = int(latest.stem)
    if value == "auto":
        return {"mode": "auto", "revision": revision}
    if not re.fullmatch(r"[0-9]{1,7}(\.[0-9]{1,4})?", value) or not 0 < float(value) <= 1000000:
        raise ValueError(f"Invalid new Syrian pound rate in {latest.name}")
    return {"mode": "manual", "rate": float(value), "revision": revision}


def install_currency(output):
    def asset(stem, extension, content):
        digest = sha256(content.encode()).hexdigest()[:12]
        name = f"{stem}-{digest}.{extension}"
        (output / "assets" / name).write_text(content)
        return "/assets/" + name

    def replace_once(s, old, new):
        if s.count(old) != 1:
            raise ValueError(f"Unexpected cart template near {old}")
        return s.replace(old, new, 1)

    template = (output / "index.html").read_text()
    script = re.search(r'<script src="(/assets/storefront-[a-f0-9]+\.js)">', template)[1]
    js = (output / script.lstrip("/")).read_text()
    js = replace_once(js, "function renderCart() {", (SOURCE / "cart.js").read_text() + "\nfunction renderCart() {")
    js = replace_once(js, "priceValue.textContent = money(subtotal);", "priceValue.textContent = cartMoney(subtotal);")
    js = replace_once(js, """const qtyValue = document.createElement("bdi");
    qtyValue.textContent = String(item.qty);""", """const qtyControls = cartQuantityControls(item, index, product);""")
    js = replace_once(js, 'qtyLine.append("الكمية: ", qtyValue);',
                      'qtyLine.append(qtyControls);')
    js = replace_once(js, "details.append(colorLine, qtyLine, priceLine);", """const unitLine = document.createElement("div");
    const unitAmount = document.createElement("bdi");
    unitAmount.textContent = cartMoney(unitPrice(product, item.color));
    unitLine.append("سعر القطعة: ", unitAmount);
    details.append(colorLine, qtyLine, unitLine, priceLine);""")
    js = replace_once(js, 'cart.length ? `الإجمالي: ${money(total)}` : ""',
                      'cart.length ? `الإجمالي: ${cartMoney(total)}` : ""')
    main = asset("storefront", "js", js)
    setting = current_setting(SOURCE / "settings")
    rate = asset("exchange-rate", "js", (SOURCE / "rate.js").read_text().replace(
        "__STORE_EXCHANGE_SETTING__", json.dumps(setting)))
    css = asset("exchange", "css", (SOURCE / "style.css").read_text())
    admin = asset("exchange-admin", "js", (SOURCE / "admin.js").read_text())

    style_anchor = re.search(r'<link rel="stylesheet" href="/assets/storefront-shared-[a-f0-9]+\.css">', template)[0]
    for page in output.rglob("index.html"):
        html = page.read_text()
        if script not in html:
            continue
        html = replace_once(html, '<div id="cart-items">', CART_CONTROLS + '<div id="cart-items">')
        html = replace_once(html, f'<script src="{script}">', f'<script src="{rate}"></script><script src="{main}">')
        html = replace_once(html, style_anchor, style_anchor + f'<link rel="stylesheet" href="{css}">')
        page.write_text(html)

    public = output / "exchange"
    public.mkdir(exist_ok=True)
    (public / "settings.json").write_text(json.dumps(setting))
    page = output / "admin" / "exchange-rate" / "index.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text((SOURCE / "admin.html").read_text().replace("__RATE__", rate).replace("__ADMIN__", admin).replace("__STYLE__", css))
