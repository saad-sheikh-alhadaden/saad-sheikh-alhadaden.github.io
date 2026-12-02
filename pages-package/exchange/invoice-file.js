async function invoiceImage(source) {
  if (!source) return null;
  try {
    const url = new URL(source, location.origin);
    if (url.origin !== location.origin || !url.pathname.startsWith("/assets/")) return null;
    const image = new Image();
    image.src = url.href;
    await image.decode();
    return image;
  } catch {
    return null;
  }
}

async function makeInvoiceFile(data) {
  const size = {width: 794, height: 1123};
  const pageSize = 6;
  const logo = await invoiceImage("/assets/saad-copper-mark-7fe00566ff1e.webp");
  const photos = await Promise.all(data.items.map(item => invoiceImage(item.image)));
  const pages = [];
  const pageCount = Math.ceil(data.items.length / pageSize);
  for (let page = 0; page < pageCount; page++) {
    const canvas = document.createElement("canvas");
    canvas.width = size.width * 2;
    canvas.height = size.height * 2;
    const ctx = canvas.getContext("2d");
    ctx.scale(2, 2);
    function fill(color, x, y, w, h) {
      ctx.fillStyle = color;
      ctx.fillRect(x, y, w, h);
    }
    function label(value, x, y, font, align = "right", dir = "rtl", maxWidth = 680, color = "#30241d") {
      ctx.font = font;
      ctx.direction = dir;
      ctx.textAlign = align;
      ctx.fillStyle = color;
      ctx.fillText(value, x, y, maxWidth);
    }
    const sans = "system-ui, sans-serif";
    const copper = "#79553e";
    fill("#fff", 0, 0, 794, 1123);
    fill(copper, 0, 0, 794, 5);
    if (logo) ctx.drawImage(logo, 373, 28, 48, 48 * logo.height / logo.width);
    label("شركة سعد شيخ الحدادين", 397, 108, "700 26px " + sans, "center");
    label("منذ 1910", 397, 130, "13px " + sans, "center", "rtl", 680, copper);
    fill("#bea58b", 48, 149, 698, 1);
    label("فاتورة", 746, 192, "700 34px " + sans);
    label(data.number, 48, 177, "700 18px " + sans, "left", "ltr");
    label(data.date, 48, 197, "13px " + sans, "left", "ltr");
    fill("#f7f3ed", 48, 216, 698, 93);
    label("بيانات الزبون والتوصيل", 730, 238, "700 14px " + sans);
    label("اسم الزبون: " + data.name, 730, 260, "14px " + sans, "right", "rtl", 340);
    label(data.phone, 64, 260, "14px " + sans, "left", "ltr", 160);
    label("رقم الموبايل", 234, 260, "13px " + sans, "left", "rtl", 120);
    label("المحافظة: " + data.governorate, 730, 280, "14px " + sans);
    label("العنوان: " + data.address.replace(/\s+/g, " "), 730, 300, "14px " + sans, "right", "rtl", 665);
    fill("#302923", 48, 324, 698, 35);
    for (const [title, x] of [["المنتج والتشطيب", 730], ["الكمية", 346], ["سعر القطعة", 223], ["المجموع", 109]]) {
      label(title, x, 346, "700 13px " + sans, x === 730 ? "right" : "center", "rtl", 300, "#fff");
    }
    const start = page * pageSize;
    for (const [j, item] of data.items.slice(start, start + pageSize).entries()) {
      const y = 359 + j * 90;
      const photo = photos[start + j];
      if (photo) {
        const scale = Math.min(58 / photo.width, 72 / photo.height);
        ctx.drawImage(photo, 730 - photo.width * scale, y + 9, photo.width * scale, photo.height * scale);
      }
      label(item.name, 658, y + 36, "700 15px " + sans, "right", "rtl", 265);
      label(item.option, 658, y + 59, "13px " + sans, "right", "rtl", 265, copper);
      for (const [value, x] of [[item.quantity, 346], [item.price, 223], [item.subtotal, 109]]) {
        label(String(value), x, y + 50, (x === 109 ? "700 " : "") + "15px " + sans, "center", "ltr", 100);
      }
      fill("#e8dfd3", 48, y + 89, 698, 1);
    }
    if (page === pageCount - 1) {
      const y = 378 + Math.min(pageSize, data.items.length - start) * 90;
      fill("#f2e9dd", 48, y, 698, 73);
      label("الإجمالي بالدولار الأميركي", 730, y + 21, "13px " + sans);
      label(data.total, 730, y + 58, "700 32px " + sans, "right", "ltr");
      label("التوصيل مجاني", 64, y + 30, "700 16px " + sans, "left");
      label(data.governorate === "دمشق" ? "خلال 24 ساعة داخل دمشق" : "خلال 7 أيام خارج دمشق", 64, y + 52, "13px " + sans, "left");
      label(data.shamCash ? "شام كاش · بانتظار التحقق من التحويل" : "الدفع عند الاستلام", 746, y + 98, "13px " + sans);
    }
    fill("#bea58b", 48, 1073, 698, 1);
    label("SAAD1910.COM", 48, 1094, "11px " + sans, "left", "ltr");
    label((page + 1) + " / " + pageCount, 746, 1094, "11px " + sans, "right", "ltr");
    const jpeg = await new Promise(resolve => canvas.toBlob(resolve, "image/jpeg", .91));
    if (!jpeg) throw new Error("Invoice rendering failed");
    pages.push(new Uint8Array(await jpeg.arrayBuffer()));
  }
  return {
    pdf: new File([invoicePdf(pages, size.width * 2, size.height * 2)], data.number + ".pdf", {type:"application/pdf"}),
    images: pages.map((jpeg, index) => new File([jpeg], data.number + (pages.length > 1 ? "-" + (index + 1) : "") + ".jpg", {type:"image/jpeg"})),
  };
}

function invoicePdf(pages, pixelWidth, pixelHeight) {
  const parts = [];
  const offsets = [0];
  const encoder = new TextEncoder();
  let length = 0;
  function append(value) {
    const bytes = typeof value === "string" ? encoder.encode(value) : value;
    parts.push(bytes);
    length += bytes.length;
  }
  function object(id, value, bytes) {
    offsets[id] = length;
    append(id + " 0 obj\n" + value);
    if (bytes) {
      append("\nstream\n");
      append(bytes);
      append("\nendstream");
    }
    append("\nendobj\n");
  }
  append("%PDF-1.4\n");
  object(1, "<< /Type /Catalog /Pages 2 0 R >>");
  object(2, "<< /Type /Pages /Count " + pages.length + " /Kids [" + pages.map((_, i) => (3 + 3*i) + " 0 R").join(" ") + "] >>");
  pages.forEach((jpeg, i) => {
    const page = 3 + 3*i;
    object(page, `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /XObject << /Im ${page+1} 0 R >> >> /Contents ${page+2} 0 R >>`);
    object(page+1, `<< /Type /XObject /Subtype /Image /Width ${pixelWidth} /Height ${pixelHeight} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.length} >>`, jpeg);
    const graphics = encoder.encode("q 595.28 0 0 841.89 0 0 cm /Im Do Q");
    object(page+2, "<< /Length " + graphics.length + " >>", graphics);
  });
  const start = length;
  append("xref\n0 " + offsets.length + "\n0000000000 65535 f \n");
  for (const offset of offsets.slice(1)) append(String(offset).padStart(10, "0") + " 00000 n \n");
  append(`trailer\n<< /Size ${offsets.length} /Root 1 0 R >>\nstartxref\n${start}\n%%EOF\n`);
  return new Blob(parts, {type:"application/pdf"});
}

const invoiceDelivery = document.getElementById("invoice-delivery");
const invoiceStatus = document.getElementById("invoice-delivery-status");
const invoiceDownload = document.getElementById("invoice-download");
const invoiceImageButton = document.getElementById("invoice-save-image");
const invoiceImageDownloads = document.getElementById("invoice-image-downloads");
let invoiceRequest;
let invoiceObjectUrls = [];
let invoiceImages = [];

function invoiceFileUrl(file) {
  const url = URL.createObjectURL(file);
  invoiceObjectUrls.push(url);
  return url;
}

function canShareInvoice(files) {
  return typeof navigator.share === "function" && navigator.canShare?.({files});
}

invoiceImageButton.addEventListener("click", async () => {
  try {
    await navigator.share({files:invoiceImages});
  } catch (error) {
    if (error.name !== "AbortError") invoiceImageDownloads.hidden = false;
  }
});
const invoiceShare = document.getElementById("invoice-share");
let invoiceShareData;

invoiceShare.addEventListener("click", async () => {
  if (!invoiceShareData) return;
  try {
    await navigator.share(invoiceShareData);
  } catch (error) {
    if (error.name !== "AbortError") {
      invoiceStatus.textContent = "تعذّرت المشاركة. نزّل الفاتورة وأرفقها بواتساب.";
    }
  }
});

async function prepareInvoiceDelivery() {
  const snapshot = cartInvoiceData();
  const version = JSON.stringify(snapshot);
  if (!invoiceRequest || invoiceRequest.version !== version) {
    invoiceRequest = {version, id: crypto.randomUUID()};
  }
  invoiceDelivery.hidden = true;
  invoiceStatus.textContent = "جارٍ تجهيز الفاتورة…";
  sendOrder.disabled = true;
  try {
    const response = await fetch(invoiceSerialEndpoint, {
      method:"POST",
      headers:{Authorization:"Bearer " + invoicePublicKey, apikey:invoicePublicKey, "Content-Type":"application/json"},
      body:JSON.stringify({id:invoiceRequest.id}),
      signal:AbortSignal.timeout(12000),
    });
    if (!response.ok) throw new Error("Invoice number unavailable");
    const {serial, issuedAt} = await response.json();
    if (!Number.isSafeInteger(serial) || serial < 1 || !Number.isFinite(Date.parse(issuedAt))) {
      throw new Error("Invalid invoice number");
    }
    const number = "SAAD-" + String(serial).padStart(6, "0");
    const date = new Intl.DateTimeFormat("en-GB", {timeZone:"Asia/Damascus"}).format(new Date(issuedAt));
    const {pdf:file, images} = await makeInvoiceFile({...snapshot, number, date, draft:false});
    if (JSON.stringify(cartInvoiceData()) !== version) {
      invoiceStatus.textContent = "تغيّر الطلب. اضغط لتجهيز الفاتورة المحدّثة.";
      return;
    }
    invoiceObjectUrls.forEach(url => URL.revokeObjectURL(url));
    invoiceObjectUrls = [];
    invoiceDownload.href = invoiceFileUrl(file);
    invoiceDownload.download = file.name;
    invoiceShareData = {files:[file]};
    invoiceShare.hidden = !canShareInvoice([file]);

    invoiceImages = images;
    invoiceImageButton.hidden = !canShareInvoice(images);
    invoiceImageDownloads.hidden = !invoiceImageButton.hidden;
    invoiceImageDownloads.replaceChildren(...images.map((image, index) => {
      const link = document.createElement("a");
      link.className = "action";
      link.href = invoiceFileUrl(image);
      link.download = image.name;
      link.textContent = images.length === 1 ? "حفظ الفاتورة كصورة" : "تنزيل صورة الصفحة " + (index + 1);
      return link;
    }));
    invoiceDelivery.hidden = false;
    invoiceStatus.textContent = "الفاتورة " + number + " جاهزة.";
  } catch {
    invoiceStatus.textContent = "تعذّر تجهيز الفاتورة. جرّب مرة ثانية.";
  } finally {
    sendOrder.disabled = false;
  }
}

function invalidateInvoiceDelivery() {
  if (!invoiceDelivery.hidden) {
    invoiceDelivery.hidden = true;
    invoiceStatus.textContent = "";
  }
}
document.getElementById("checkout").addEventListener("input", invalidateInvoiceDelivery);
