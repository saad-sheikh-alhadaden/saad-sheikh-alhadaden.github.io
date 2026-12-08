const orderSummaryTitle = "ملخّص الطلب";
const orderSummaryNotice = "معاينة قبل التأكيد · ليست فاتورة نهائية";

function renderOrderInvoice(invoice) {
  function escapeText(value) {
    return String(value ?? "").replace(/[&<>"']/g, char =>
      ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[char]);
  }
  function field(label, value, direction = "rtl") {
    return `<div><dt>${label}</dt><dd><bdi dir="${direction}">${escapeText(value)}</bdi></dd></div>`;
  }
  function productPhoto(value) {
    if (!value) return "";
    const url = new URL(value, location.origin);
    if (url.origin !== location.origin || !url.pathname.startsWith("/assets/")) return "";
    return `<img alt="" src="${escapeText(url.href)}" width="66" height="82">`;
  }
  const lines = invoice.items.map(item => `<tr>
    <td><div class="item">${productPhoto(item.image)}<div>
      <strong>${escapeText(item.name)}</strong>
      <span class="finish"><bdi>${escapeText(item.option)}</bdi></span>
    </div></div></td>
    <td><bdi dir="ltr">${escapeText(item.quantity)}</bdi></td>
    <td><bdi dir="ltr">${escapeText(item.price)}</bdi></td>
    <td><bdi dir="ltr">${escapeText(item.subtotal)}</bdi></td>
  </tr>`).join("");
  return `<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${invoice.draft ? orderSummaryTitle : "فاتورة " + escapeText(invoice.number)}</title>
  <style>
  *{box-sizing:border-box}body{margin:0;color:#242321;background:#f7f3ed;font:14px/1.6 "Noto Sans Arabic",system-ui,sans-serif}
  main{width:min(100%,210mm);min-height:297mm;margin:auto;padding:10mm 14mm 9mm;background:white;border-top:5px solid #755441}
  header{text-align:center;border-bottom:1px solid #bea58b;padding-bottom:16px;margin-bottom:16px}
  header img{width:48px;height:auto;display:block;margin:0 auto 8px}header strong{display:block;font-size:25px;line-height:1.45;color:#30241d}
  .since{display:flex;justify-content:center;align-items:center;gap:7px;color:#79553e;font-size:12px}
  .since::before,.since::after{content:"";height:1px;width:19px;background:#ae805e}
  .intro,.summary,.payment{display:flex;align-items:center;justify-content:space-between;gap:10px}
  h1{margin:0;font-size:32px}.meta{text-align:left;font-size:12px}.meta strong{display:block;font-size:17px}
  section.customer{margin:15px 0 18px;background:#f7f3ed;border-inline-start:2px solid #bea58b;padding:10px 14px}
  h2{font-size:14px;margin:0 0 5px}dl{display:grid;grid-template-columns:1fr 1fr;gap:4px 12px;margin:0}
  dl div{display:flex;flex-wrap:wrap;gap:2px 9px}dl div:last-child{grid-column:1/-1}
  dt{font-weight:700}dd{margin:0;overflow-wrap:anywhere;min-width:0}
  table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{text-align:center;padding:7px 3px}
  th{background:#302923;color:white;font-size:12px}th:first-child{text-align:right;width:54%;padding-inline-start:8px}
  td{border-bottom:1px solid #e8dfd3}td:last-child{font-weight:700;color:#704d36}
  .item{display:flex;align-items:center;text-align:right;gap:10px}.item img{width:66px;height:82px;object-fit:cover;border-radius:4px}
  .finish{display:block;font-size:12px;color:#514943}
  .summary{margin-top:20px;padding:12px 15px;background:#f2e9dd;border-inline-start:3px solid #a47759}
  .summary .holiday-invoice-saving{display:block;color:#614633;font-size:12px;margin-bottom:3px}
  .summary .holiday-invoice-saving bdi{display:inline;font:inherit}
  .summary bdi{display:block;font:bold 36px/1.1 Georgia,serif}.delivery strong{display:block;color:#614633}
  .payment{padding:10px 0;font-size:12px;flex-wrap:wrap}.issue-status{color:#665a50}
  footer{border-top:1px solid #bea58b;padding-top:10px;margin-top:12px;color:#665a50;font-size:11px}
  @media(max-width:500px){main{padding:16px;min-height:0}header strong{font-size:19px}
  .item{gap:5px}.item img{width:40px;height:50px}td{font-size:12px}th{font-size:10px}}
  @page{size:A4;margin:10mm}
  @media print{body{background:white;print-color-adjust:exact;-webkit-print-color-adjust:exact}
  main{width:100%;min-height:0;padding:0;border:0}tr,.summary,.payment,.customer{break-inside:avoid}
  thead{display:table-header-group}}
  </style><main>
  <header><img src="/assets/saad-copper-mark-7fe00566ff1e.webp" alt="" width="48" height="43">
  <strong>شركة سعد شيخ الحدادين</strong><div class="since" lang="en" dir="ltr">EST. 1910</div></header>
  <div class="intro"><h1>${invoice.draft ? orderSummaryTitle : "فاتورة"}</h1><div class="meta">${invoice.draft ? "" : `رقم الفاتورة<strong><bdi dir="ltr">${escapeText(invoice.number)}</bdi></strong>`}<bdi dir="ltr">${escapeText(invoice.date)}</bdi></div></div>
  ${invoice.draft ? "" : `<section class="customer"><h2>بيانات الزبون والتوصيل</h2><dl>
  ${field("اسم الزبون", invoice.name)}${field("رقم الموبايل", invoice.phone, "ltr")}
  ${field("المحافظة", invoice.governorate || "—")}${field("العنوان التفصيلي", invoice.address)}
  </dl></section>`}
  <table><thead><tr><th>المنتج والتشطيب</th><th>الكمية</th><th>سعر القطعة</th><th>المجموع</th></tr></thead><tbody>${lines}</tbody></table>
  <div class="summary"><div>${invoice.saving ? `<span class="holiday-invoice-saving">${escapeText(invoice.savingLabel || holidayLabel)} <bdi dir="ltr">−${escapeText(invoice.saving)}</bdi></span>` : ""}${invoice.saving ? "الإجمالي بعد الحسم" : "الإجمالي بالدولار الأميركي"}<bdi dir="ltr">${escapeText(invoice.total)}</bdi></div><div class="delivery">
  <strong>التوصيل مجاني</strong>${!invoice.governorate ? "خلال 24 ساعة داخل دمشق و7 أيام خارجها" : invoice.governorate === "دمشق" ? "خلال 24 ساعة داخل دمشق" : "خلال 7 أيام خارج دمشق"}</div></div>
  <div class="payment"><span><strong>طريقة الدفع</strong> · ${invoice.shamCash ? "شام كاش" : "الدفع عند الاستلام"}</span>
  <span class="issue-status">${invoice.draft ? orderSummaryNotice : invoice.shamCash ? "بانتظار التحقق من التحويل" : "الدفع عند التسليم"}</span></div>
  <footer><bdi dir="ltr">SAAD1910.COM</bdi></footer>
  </main></html>`;
}

function cartInvoiceData() {
  const value = id => document.getElementById(id).value.trim();
  let original = 0;
  const items = cart.map(item => {
    const product = products[itemProduct(item)];
    const price = unitPrice(product, item.color);
    original += originalUnitPrice(product, item.color) * item.qty;
    return {
      name: product.bundleName || product.listLabel || product.name,
      option: itemColorLabel(product, item.color),
      quantity: item.qty,
      price: money(price),
      subtotal: money(price * item.qty),
      amount: price * item.qty,
      image: product.images?.[item.color],
    };
  });
  const total = items.reduce((sum, item) => sum + item.amount, 0);
  const savings = holidaySavings(original, total);
  return {
    number: "معاينة قبل إصدار الفاتورة",
    date: new Intl.DateTimeFormat("en-GB", {timeZone: "Asia/Damascus"}).format(new Date()),
    name: value("customer-name") || "—",
    phone: value("customer-phone") || "—",
    governorate: value("customer-governorate"),
    address: value("customer-address") || "—",
    total: money(total),
    saving: savings > 0 ? money(savings) : null,
    savingLabel: savings > 0 ? storefrontDiscountLabel(cart.map(item => products[itemProduct(item)])) : null,
    shamCash: useShamCash(),
    items,
    draft: true,
  };
}

function previewCartInvoice(event) {
  const trigger = event.currentTarget;
  const dialog = document.createElement("dialog");
  dialog.setAttribute("aria-label", orderSummaryTitle);
  dialog.dir = "rtl";
  Object.assign(dialog.style, {
    position: "fixed", inset: "0", width: "100%", height: "100%",
    maxWidth: "none", maxHeight: "none", boxSizing: "border-box", padding: "0",
    margin: "0", border: "0", background: "#f7f3ed", overflow: "auto",
    overscrollBehavior: "contain",
  });
  const host = document.createElement("div");
  const content = host.attachShadow({mode: "open"});
  const snapshot = {...cartInvoiceData(), number:"", name:"", phone:"", governorate:"", address:""};
  const preview = new DOMParser().parseFromString(renderOrderInvoice(snapshot), "text/html");
  const style = document.createElement("style");
  style.textContent = preview.querySelector("style").textContent.replaceAll("body{", ":host{") + `
    :host{display:block}
    .invoice-toolbar{position:sticky;top:0;z-index:1;display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;
      padding:calc(10px + env(safe-area-inset-top,0px)) 12px 10px;background:#f7f3ed;
      border-bottom:1px solid #bea58b}
    .invoice-close{display:inline-flex;align-items:center;gap:8px;min-height:44px;
      padding:6px 15px;border:1px solid #c8a576;border-radius:999px;
      background:#302923;color:#fff;font:700 14px system-ui;cursor:pointer}
    .invoice-close span{font-size:23px;line-height:1}
    .invoice-close:focus-visible{outline:2px solid #79553e;outline-offset:3px}
    main img{-webkit-touch-callout:none}
    @media print{:host{display:none}}`;
  const toolbar = document.createElement("div");
  toolbar.className = "invoice-toolbar";
  const close = document.createElement("button");
  close.type = "button";
  close.className = "invoice-close";
  close.innerHTML = '<span aria-hidden="true">×</span> إغلاق الملخّص';
  close.addEventListener("click", () => dialog.close());
  const imageOptions = document.createElement("div");
  imageOptions.style.cssText = "display:flex;flex-wrap:wrap;gap:6px";
  const urls = [];
  imageOptions.textContent = "جارٍ تجهيز حفظ ملخّص الطلب…";
  toolbar.append(close, imageOptions);
  makeInvoicePages(snapshot).then(({pages}) => {
    if (!dialog.open) return;
    imageOptions.textContent = "";
    addInvoiceImageLinks(imageOptions, pages, "SAAD-Order-Summary", urls, "invoice-close", "حفظ ملخّص الطلب");
  }).catch(() => {
    imageOptions.textContent = "تعذّر تجهيز صورة ملخّص الطلب.";
  });
  content.append(style, toolbar, preview.querySelector("main"));
  content.addEventListener("contextmenu", event => {
    if (event.target instanceof HTMLImageElement) event.preventDefault();
  });
  content.addEventListener("dragstart", event => {
    if (event.target instanceof HTMLImageElement) event.preventDefault();
  });
  dialog.append(host);
  document.body.append(dialog);
  dialog.addEventListener("close", () => {
    for (const url of urls) URL.revokeObjectURL(url);
    dialog.remove();
    trigger.focus({preventScroll: true});
  }, {once: true});
  dialog.showModal();
  close.focus({preventScroll: true});
}
