"""Add cart currency display and publish the store owner's confirmed rate setting."""
from datetime import datetime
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


GOVERNORATES = (
    "دمشق", "ريف دمشق", "حلب", "إدلب", "حمص", "حماة", "اللاذقية", "طرطوس",
    "درعا", "السويداء", "القنيطرة", "دير الزور", "الرقة", "الحسكة",
)
DELIVERY_CONTROLS = (
    '<label class="field">المحافظة<select id="customer-governorate" autocomplete="address-level1" required>'
    '<option value="" selected disabled>اختر المحافظة</option>'
    + "".join(f'<option>{name}</option>' for name in GOVERNORATES)
    + '</select></label>'
    '<label class="field">العنوان التفصيلي<textarea id="customer-address" rows="3" '
    'autocomplete="street-address" required></textarea></label>'
    '<aside class="cart-delivery"><strong>التوصيل مجاني لجميع الطلبات</strong>'
    '<span>يصلك طلبك خلال <bdi dir="ltr">24</bdi> ساعة داخل دمشق، '
    'وخلال <bdi dir="ltr">7</bdi> أيام خارج دمشق، من تاريخ الطلب.</span></aside>'
)

PAYMENT_CONTROLS = """<fieldset class="cart-payment">
<legend>طريقة الدفع</legend>
<p id="cart-prepay-policy" hidden>لهالمحافظة، الدفع قبل الشحن. اختار شام كاش أو حوالة مالية.</p>
<label data-payment-option="delivery"><input type="radio" name="cart-payment" value="delivery" checked> الدفع عند الاستلام</label>
<label><input type="radio" name="cart-payment" value="sham-cash" aria-describedby="cart-sham-cash-note"> شام كاش</label>
<label data-payment-option="money-transfer" hidden><input type="radio" name="cart-payment" value="money-transfer" aria-describedby="cart-money-transfer-note" disabled> حوالة مالية</label>
<p id="cart-money-transfer-note" hidden>جهّز الطلب وتواصل مع الشركة عبر واتساب لتأخذ تفاصيل الحوالة قبل الدفع. الشحن بعد تأكيد التحويل.</p>
<div id="cart-sham-cash-note" hidden>
<p>مبلغ التحويل بالدولار الأميركي <bdi dir="ltr" id="cart-sham-cash-amount"></bdi></p>
<img src="__SHAM_CASH_QR__" alt="رمز استلام شام كاش باسم أحمد منذر شيخ الحدادين" width="720" height="1016" loading="lazy" decoding="async">
<label for="cart-sham-cash-wallet">معرّف المحفظة</label>
<input id="cart-sham-cash-wallet" dir="ltr" type="text" readonly value="abe52663a5adb9a7c048acf4923fe817">
<button type="button" class="action" id="cart-copy-wallet">نسخ معرّف المحفظة</button>
<small id="cart-wallet-status" role="status"></small>
<p>امسح الرمز أو انسخ المعرّف وافتح تطبيق شام كاش للتحويل. بعد التحويل، أرسل الفاتورة عبر واتساب وأرفق إيصال التحويل في المحادثة نفسها.</p>
</div>
</fieldset>"""

INVOICE_DELIVERY = """<p id="invoice-delivery-status" role="status"></p>
<small class="invoice-link-note">يُنشأ رابط مشفّر للفاتورة صالح لمدة 7 أيام لإرساله عبر واتساب.</small>
<dialog id="invoice-delivery" dir="rtl" aria-labelledby="invoice-ready-title" aria-describedby="invoice-ready-instructions">
  <div class="invoice-delivery-heading">
    <h2 id="invoice-ready-title">الفاتورة جاهزة</h2>
    <button type="button" id="invoice-delivery-close" aria-label="إغلاق" autofocus>×</button>
  </div>
  <bdi id="invoice-ready-number" dir="ltr"></bdi>
  <p id="invoice-ready-instructions">افتح محادثة الشركة مباشرةً برسالة فيها رابط الفاتورة. الحفظ اختياري.</p>
  <button type="button" id="invoice-whatsapp" class="action" disabled>فتح محادثة SAAD عبر واتساب</button>
  <p id="invoice-share-status" role="status"></p>
  <button type="button" id="invoice-link-retry" class="action" hidden>إعادة تجهيز رابط الفاتورة</button>
  <a id="invoice-download" class="action" download>حفظ الفاتورة PDF</a>
  <details id="invoice-file-options">
    <summary>حفظ صورة الفاتورة</summary>
    <div id="invoice-image-options"></div>
  </details>
</dialog>"""

PAYMENT_SCRIPT = """
const paymentControls = document.querySelector(".cart-payment");
const checkoutGovernorate = document.getElementById("customer-governorate");
const prepaidGovernorates = new Set(["الحسكة", "الرقة", "دير الزور", "إدلب", "القنيطرة"]);
const checkoutNeedsPrepayment = () => prepaidGovernorates.has(checkoutGovernorate.value);
const paymentDelivery = paymentControls.querySelector('input[value="delivery"]');
const paymentTransfer = paymentControls.querySelector('input[value="money-transfer"]');
const selectedCheckoutPayment = () => {
  const method = paymentControls.querySelector('input[name="cart-payment"]:checked')?.value;
  if (method === "sham-cash") return method;
  if (checkoutNeedsPrepayment()) return method === "money-transfer" ? method : "";
  return method === "delivery" ? method : "";
};
const useShamCash = () => selectedCheckoutPayment() === "sham-cash";
const shamCashNote = document.querySelector("#cart-sham-cash-note");
const shamCashAmount = document.querySelector("#cart-sham-cash-amount");
const walletField = document.querySelector("#cart-sham-cash-wallet");
const walletStatus = document.querySelector("#cart-wallet-status");
const sendOrder = document.querySelector("#send-order");
document.querySelector("#cart-copy-wallet").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(walletField.value);
    walletStatus.textContent = "تم نسخ معرّف المحفظة.";
  } catch {
    walletField.focus();
    walletField.select();
    walletStatus.textContent = "المعرّف محدّد. استخدم خيار النسخ على هاتفك.";
  }
});
function updatePaymentNote() {
  const restricted = checkoutNeedsPrepayment();
  paymentDelivery.closest("label").hidden = paymentDelivery.disabled = restricted;
  paymentTransfer.closest("label").hidden = paymentTransfer.disabled = !restricted;
  if (restricted && paymentDelivery.checked) paymentDelivery.checked = false;
  if (!restricted && (paymentTransfer.checked || !selectedCheckoutPayment())) paymentDelivery.checked = true;
  const method = selectedCheckoutPayment();
  document.getElementById("cart-prepay-policy").hidden = !restricted;
  document.getElementById("cart-money-transfer-note").hidden = method !== "money-transfer";
  shamCashNote.hidden = method !== "sham-cash";
  sendOrder.textContent = "تجهيز الفاتورة والطلب";
}
paymentControls.addEventListener("change", updatePaymentNote);
checkoutGovernorate.addEventListener("change", updatePaymentNote);
window.addEventListener("pageshow", updatePaymentNote);
updatePaymentNote();
"""

PAYMENT_STYLE = """
.cart-line .cart-line-actions{display:flex;align-items:center;justify-content:space-between;gap:8px;grid-column:1/-1}
.cart-line .cart-invoice-button{color:var(--gold,#dec090);border-color:#aa8f64;min-height:44px}
#invoice-delivery-status:empty{display:none}
#invoice-delivery{box-sizing:border-box;width:min(380px,calc(100% - 32px));max-height:calc(100% - 32px);max-height:calc(100dvh - 32px);margin:auto;padding:16px 18px;border:1px solid #aa8f64;border-radius:16px;background:#1d1914;color:#f6eee1;box-shadow:0 12px 40px #0008;overflow:auto;overscroll-behavior:contain}
#invoice-delivery[open]{display:grid;gap:10px}
#invoice-delivery::backdrop{background:#0009}
.invoice-delivery-heading{display:flex;align-items:center;justify-content:space-between;gap:8px}
#invoice-ready-title{margin:0;font-size:1.2rem}
#invoice-delivery-close{width:44px;height:44px;padding:0;border:1px solid #aa8f64;border-radius:50%;background:transparent;color:inherit;font:inherit;font-size:1.5rem;cursor:pointer}
#invoice-ready-number{justify-self:start;color:#dec090;font-size:.875rem}
#invoice-ready-instructions{margin:0 0 4px;font-size:.9375rem;line-height:1.55}
#invoice-delivery .action{box-sizing:border-box;display:flex;align-items:center;justify-content:center;text-align:center}
#invoice-whatsapp{min-height:44px;background:#dec090;border:1px solid #dec090;color:#282018;font:inherit;font-weight:700;cursor:pointer}
#invoice-whatsapp:disabled{opacity:.55;cursor:default}
#invoice-link-retry[hidden]{display:none}
#invoice-link-retry{min-height:44px;background:transparent;color:#dec090;border:1px solid #aa8f64}
.invoice-link-note{display:block;margin:8px 0;color:inherit;line-height:1.55}
#invoice-share-status{margin:0;color:#dec090;font-size:.875rem;line-height:1.55}
#invoice-share-status:empty{display:none}
#invoice-file-options summary{padding:9px 0;color:#dec090;font-size:.875rem;cursor:pointer}
#invoice-image-options{display:grid;gap:6px;margin-top:6px}
#invoice-download,#invoice-image-options .action{min-height:44px;background:transparent;border:1px solid #aa8f64;color:#f6eee1;font-size:.9375rem}
#checkout #customer-name,#checkout #customer-phone,#checkout #customer-address,#checkout #customer-governorate{font-size:max(16px,1em);width:100%;max-width:100%;box-sizing:border-box}
#checkout #customer-phone{direction:ltr;text-align:left}
.cart-delivery{margin:0 0 16px;padding:12px 14px;border-inline-start:2px solid #c8a576;background:#a47e481a}
.cart-delivery strong{display:block;color:var(--gold,#dec090);font-weight:700}
.cart-delivery span{display:block;font-size:.9em;line-height:1.55}
#customer-governorate{width:100%;min-height:44px;font:inherit;color:#2e261e;background:#fff;border:1px solid #aa8f64;border-radius:8px;padding:7px 10px}
.cart-payment{margin:0 0 16px;padding:12px;border:1px solid #aa8f6470;border-radius:12px}
.cart-payment legend{padding-inline:6px;font-weight:700}
.cart-payment label{display:flex;align-items:center;gap:8px;min-height:44px;cursor:pointer}
.cart-payment label[hidden],.cart-payment p[hidden]{display:none}
.cart-payment input{accent-color:#a47e48}
.cart-payment p{margin:8px 0 0;font-size:.9em;line-height:1.55}
#cart-sham-cash-note img{display:block;width:min(100%,220px);height:auto;margin:12px auto;border-radius:12px}
#cart-sham-cash-wallet{box-sizing:border-box;width:100%;margin-bottom:8px;font-size:16px}
#cart-wallet-status{display:block;margin-top:6px}
"""


def current_setting(directory):
    versions = sorted(p for p in directory.glob("*.txt") if re.fullmatch(r"\d{8}\.txt", p.name))
    latest = versions[-1]
    value = latest.read_text().strip()
    revision = int(latest.stem)
    if value == "auto":
        snapshot = json.loads((SOURCE / "daily-rate.json").read_text())
        rate = snapshot["rate"]
        published = datetime.fromisoformat(snapshot["publishedAt"])
        updated = datetime.fromisoformat(snapshot["sourceUpdatedAt"])
        if type(rate) not in (int, float) or not 0 < rate <= 1000000 or updated > published:
            raise ValueError("Invalid daily exchange snapshot")
        return {"mode": "auto", "revision": revision, "rate": rate,
                "updated": int(published.timestamp() * 1000)}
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

    qr = (SOURCE / "sham-cash-receive.jpeg").read_bytes()
    qr_name = f"sham-cash-receive-{sha256(qr).hexdigest()[:12]}.jpeg"
    (output / "assets" / qr_name).write_bytes(qr)
    payment_controls = PAYMENT_CONTROLS.replace("__SHAM_CASH_QR__", "/assets/" + qr_name)

    template = (output / "index.html").read_text()
    script = re.search(r'<script src="(/assets/storefront-[a-f0-9]+\.js)">', template)[1]
    js = (output / script.lstrip("/")).read_text()
    js = replace_once(js, "function renderCart() {", (SOURCE / "cart.js").read_text() + PAYMENT_SCRIPT + "\nfunction renderCart() {")
    js = replace_once(js, "priceValue.textContent = money(subtotal);", "priceValue.textContent = cartMoney(subtotal);")
    js = js.replace('name.textContent = product.name;', 'name.textContent = product.bundleName || product.name;')
    js = js.replace('product.legacyOptions ? "إجمالي القطع: " : "إجمالي هذا اللون: "',
                    'product.bundleId ? "إجمالي الأطقم: " : product.legacyOptions ? "إجمالي القطع: " : "إجمالي هذا اللون: "')

    js = replace_once(js, """const qtyValue = document.createElement("bdi");
    qtyValue.textContent = String(item.qty);""", """const qtyControls = cartQuantityControls(item, index, product);""")
    js = replace_once(js, 'qtyLine.append("الكمية: ", qtyValue);',
                      'qtyLine.append(qtyControls);')
    js = replace_once(js, "details.append(colorLine, qtyLine, priceLine);", """const unitLine = document.createElement("div");
    const unitAmount = document.createElement("bdi");
    unitAmount.textContent = cartMoney(unitPrice(product, item.color));
    unitLine.append(product.bundleId ? "سعر الطقم: " : "سعر القطعة: ", unitAmount);
    details.append(colorLine, qtyLine, unitLine, priceLine);""")
    js = replace_once(js, 'cart.length ? `الإجمالي: ${money(total)}` : ""',
                      'cart.length ? `الإجمالي: ${cartMoney(total)}` : ""')
    checkout_hook = 'document.querySelector("#checkout").hidden = !cart.length;'
    js = replace_once(js, checkout_hook, 'shamCashAmount.textContent = money(total);\n  ' + checkout_hook)
    js = replace_once(js, '"يرجى تأكيد الطلب والتوصيل."].join', """useShamCash() ? "طريقة الدفع: شام كاش" : "طريقة الدفع: الدفع عند الاستلام",
    useShamCash() ? "الإيصال مرفق برسالة واتساب أو يُرسل بعدها. الدفعة بانتظار التحقق." : "يرجى تأكيد الطلب والتوصيل."].join""")
    js = replace_once(js, 'const address = document.querySelector("#customer-address").value.trim();',
                      'const address = document.querySelector("#customer-address").value.trim();\n  '
                      'const governorate = document.querySelector("#customer-governorate").value;')
    js = replace_once(js, 'if (!name || !phone || !address)', 'if (!name || !phone || !governorate || !address)')
    js = replace_once(js, 'يرجى تعبئة الاسم ورقم الهاتف والعنوان قبل إرسال الطلب.',
                      'يرجى تعبئة الاسم ورقم الهاتف والمحافظة والعنوان التفصيلي قبل إرسال الطلب.')
    js = replace_once(js, 'function renderCart() {',
                      "\n".join((SOURCE / name).read_text() for name in
                                ("invoice-endpoint.js", "invoice.js", "invoice-render.js", "invoice-link.js", "invoice-file.js"))
                      + "\nfunction renderCart() {\n  invalidateInvoiceDelivery();")
    js = replace_once(js, 'row.append(name, details, remove);', """const actions = document.createElement("div");
    actions.className = "cart-line-actions";
    actions.append(remove);
    if (index === cart.length - 1) {
      const invoice = document.createElement("button");
      invoice.type = "button";
      invoice.className = "cart-invoice-button";
      invoice.textContent = "عرض ملخّص الطلب";
      invoice.addEventListener("click", previewCartInvoice);
      actions.append(invoice);
    }
    row.append(name, details, actions);""")
    order_start = js.index('document.querySelector("#send-order").addEventListener')
    order_lines = js.index('  let total = 0;', order_start)
    order_end = js.index('\n});', order_lines)
    js = js[:order_lines] + '  prepareInvoiceDelivery();' + js[order_end:]
    main = asset("storefront", "js", js)
    setting = current_setting(SOURCE / "settings")
    rate = asset("exchange-rate", "js", (SOURCE / "rate.js").read_text().replace(
        "__STORE_EXCHANGE_SETTING__", json.dumps(setting)))
    css = asset("exchange", "css", (SOURCE / "style.css").read_text() + PAYMENT_STYLE)
    admin = asset("exchange-admin", "js", (SOURCE / "admin.js").read_text())

    style_anchor = re.search(r'<link rel="stylesheet" href="/assets/storefront-shared-[a-f0-9]+\.css">', template)[0]
    for page in output.rglob("index.html"):
        html = page.read_text()
        if script not in html:
            continue
        html = replace_once(html, '<label class="field">المحافظة والعنوان'
                            '<textarea id="customer-address" rows="3" required></textarea></label>',
                            DELIVERY_CONTROLS)
        html = replace_once(html, '<div id="cart-items">', CART_CONTROLS + '<div id="cart-items">')
        html = replace_once(html, '<button type="button" class="action" id="send-order"',
                            payment_controls + '<button type="button" class="action" id="send-order"')
        html = replace_once(html, 'إرسال الطلب عبر واتساب</button>', 'تجهيز الفاتورة والطلب</button>' + INVOICE_DELIVERY)
        html = replace_once(html, '<p class="note">سيُفتح واتساب برسالة جاهزة تتضمن تفاصيل الطلب. '
                            'إرسال الرسالة هو الخطوة النهائية لتقديم الطلب، ويؤكد المتجر التوفر والتوصيل.</p>', '')
        html = replace_once(html, f'<script src="{script}">', f'<script src="{rate}"></script><script src="{main}">')
        html = replace_once(html, style_anchor, style_anchor + f'<link rel="stylesheet" href="{css}">')
        page.write_text(html)

    public = output / "exchange"
    public.mkdir(exist_ok=True)
    (public / "settings.json").write_text(json.dumps(setting))
    page = output / "admin" / "exchange-rate" / "index.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text((SOURCE / "admin.html").read_text().replace("__RATE__", rate).replace("__ADMIN__", admin).replace("__STYLE__", css))

    viewer_js = asset("invoice-view", "js", "\n".join((SOURCE / name).read_text() for name in
        ("invoice-endpoint.js", "invoice-render.js", "invoice-link.js", "invoice-view.js")))
    viewer_css = asset("invoice-view", "css", (SOURCE / "invoice-view.css").read_text())
    viewer_page = output / "order-invoice" / "index.html"
    viewer_page.parent.mkdir(exist_ok=True)
    viewer_page.write_text((SOURCE / "invoice-view.html").read_text()
        .replace("__SCRIPT__", viewer_js).replace("__STYLE__", viewer_css))
