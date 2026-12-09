const holidayLabel = "الحسم";
const invoiceViewStatus = document.getElementById("invoice-view-status");
const invoiceViewClose = document.getElementById("invoice-view-close");
const invoiceViewUrls = [];
let invoiceViewClosed = false;
function invoiceViewUrl(blob) {
  const url = URL.createObjectURL(blob);
  invoiceViewUrls.push(url);
  return url;
}

invoiceViewClose.addEventListener("click", () => {
  invoiceViewClosed = true;
  for (const url of invoiceViewUrls.splice(0)) URL.revokeObjectURL(url);
  document.getElementById("invoice-view-download").removeAttribute("href");
  document.getElementById("invoice-view-pages").replaceChildren();
  document.getElementById("invoice-view-number").textContent = "";
  invoiceViewStatus.textContent = "";
  document.getElementById("invoice-view-content").hidden = true;
  invoiceViewClose.hidden = true;
  const closed = document.getElementById("invoice-view-closed");
  closed.hidden = false;
  closed.querySelector("h2").focus({preventScroll:true});
  // A web page cannot force-close the host app's browser.
  // Return when browser history exists, otherwise hide the invoice in place.
  if (history.length > 1 && (document.referrer || history.length > 2)) history.back();
  else if (window.opener) window.close();
});

async function viewSharedInvoice() {
  const match = invoiceShareKeyPattern.exec(location.hash.slice(1));
  if (!match) {
    invoiceViewStatus.textContent = "الرابط ناقص أو غير صالح. افتح رابط الفاتورة الكامل من رسالة واتساب.";
    return;
  }
  const [, id, key] = match;
  try {
    const result = await invoiceLinkCall({op:"read",id,receiptAccess:await invoiceReceiptAccess(key)});
    if (invoiceViewClosed) return;
    if (!result) {
      invoiceViewStatus.textContent = "رابط الفاتورة غير متاح أو انتهت صلاحيته. تفاصيل الطلب الأساسية موجودة برسالة واتساب.";
      return;
    }
    const privateInvoice = await decryptInvoiceFromLink(id,key,result.payload);
    const invoice = result.verified === true ? applyInvoiceReceipt(privateInvoice,result.receipt) : privateInvoice;
    const {pages,pixelWidth,pixelHeight} = await makeInvoicePages(invoice);
    if (invoiceViewClosed) return;
    document.getElementById("invoice-view-number").textContent = invoice.number;
    const container = document.getElementById("invoice-view-pages");
    pages.forEach((bytes,index) => {
      const photo = document.createElement("img");
      photo.src = invoiceViewUrl(new Blob([bytes],{type:"image/jpeg"}));
      photo.alt = "صورة الفاتورة " + invoice.number + " · صفحة " + (index + 1);
      photo.width = pixelWidth;
      photo.height = pixelHeight;
      container.append(photo);
    });
    const download = document.getElementById("invoice-view-download");
    download.href = invoiceViewUrl(invoicePdf(pages,pixelWidth,pixelHeight));
    download.download = invoice.number + ".pdf";
    download.hidden = false;
    invoiceViewStatus.textContent = result.verified === true
      ? "السعر مثبّت من متجر SAAD · لا يعني تأكيد الدفع."
      : "فاتورة من النظام السابق · السعر غير موثّق. راجع المتجر قبل الدفع.";
  } catch {
    if (invoiceViewClosed) return;
    invoiceViewStatus.textContent = "ما قدرنا نفتح الفاتورة. تأكد إن الرابط كامل وأعد تحميل الصفحة.";
  }
}
viewSharedInvoice();
