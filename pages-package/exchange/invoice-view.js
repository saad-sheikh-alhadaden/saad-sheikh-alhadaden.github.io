const holidayLabel = "الحسم";
const invoiceViewStatus = document.getElementById("invoice-view-status");

async function viewSharedInvoice() {
  const match = invoiceShareKeyPattern.exec(location.hash.slice(1));
  if (!match) {
    invoiceViewStatus.textContent = "الرابط ناقص أو غير صالح. افتح رابط الفاتورة الكامل من رسالة واتساب.";
    return;
  }
  const [, id, key] = match;
  try {
    const result = await invoiceLinkCall({op:"read",id});
    if (!result) {
      invoiceViewStatus.textContent = "رابط الفاتورة غير متاح أو انتهت صلاحيته. تفاصيل الطلب الأساسية موجودة برسالة واتساب.";
      return;
    }
    const invoice = await decryptInvoiceFromLink(id,key,result.payload);
    const {pages,pixelWidth,pixelHeight} = await makeInvoicePages(invoice);
    document.getElementById("invoice-view-number").textContent = invoice.number;
    const container = document.getElementById("invoice-view-pages");
    pages.forEach((bytes,index) => {
      const photo = document.createElement("img");
      photo.src = URL.createObjectURL(new Blob([bytes],{type:"image/jpeg"}));
      photo.alt = "صورة الفاتورة " + invoice.number + " · صفحة " + (index + 1);
      photo.width = pixelWidth;
      photo.height = pixelHeight;
      container.append(photo);
    });
    const download = document.getElementById("invoice-view-download");
    download.href = URL.createObjectURL(invoicePdf(pages,pixelWidth,pixelHeight));
    download.download = invoice.number + ".pdf";
    download.hidden = false;
    invoiceViewStatus.textContent = "";
  } catch {
    invoiceViewStatus.textContent = "ما قدرنا نفتح الفاتورة. تأكد إن الرابط كامل وأعد تحميل الصفحة.";
  }
}
viewSharedInvoice();
