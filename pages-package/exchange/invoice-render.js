function applyInvoiceReceipt(invoice, receipt) {
  if (!receipt || receipt.currency !== "USD" || !Number.isSafeInteger(receipt.serial) || receipt.serial < 1 ||
      !Array.isArray(receipt.items) || !receipt.items.length || !Number.isSafeInteger(receipt.total)) {
    throw new Error("Verified invoice receipt unavailable");
  }
  const format = cents => "$" + (cents / 100).toFixed(2).replace(/\.00$/, "");
  return {
    ...invoice,
    number:"SAAD-" + String(receipt.serial).padStart(6,"0"),
    governorate:receipt.governorate,
    paymentMethod:receipt.paymentMethod,
    shamCash:receipt.paymentMethod === "sham-cash",
    total:format(receipt.total),
    saving:receipt.saving > 0 ? format(receipt.saving) : null,
    savingLabel:"الحسم",
    items:receipt.items.map(line=>({name:line.name,option:line.variant,quantity:line.qty,
      price:format(line.unit),subtotal:format(line.subtotal),image:line.image})),
  };
}

// Old links carry only shamCash. Keep their payment wording intact.
function invoicePaymentMethod(invoice) {
  if (Object.prototype.hasOwnProperty.call(invoice, "paymentMethod")) return invoice.paymentMethod;
  return invoice.shamCash ? "sham-cash" : "delivery";
}

function invoicePaymentLabel(invoice) {
  switch (invoicePaymentMethod(invoice)) {
    case "money-transfer": return "حوالة مالية";
    case "sham-cash": return "شام كاش";
    case "delivery": return "الدفع عند الاستلام";
    default: return "لم تُحدّد بعد";
  }
}

function invoicePaymentStatus(invoice) {
  switch (invoicePaymentMethod(invoice)) {
    case "money-transfer": return "بانتظار الحوالة وتأكيدها";
    case "sham-cash": return "بانتظار التحقق من التحويل";
    case "delivery": return "الدفع عند التسليم";
    default: return "";
  }
}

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

async function makeInvoicePages(data) {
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
    label("EST. 1910", 397, 130, "13px " + sans, "center", "ltr", 680, copper);
    fill("#bea58b", 48, 149, 698, 1);
    label(data.draft ? orderSummaryTitle : "فاتورة", 746, 192, "700 34px " + sans);
    if (data.draft) label(orderSummaryNotice, 746, 222, "14px " + sans, "right", "rtl", 680, copper);
    else label(data.number, 48, 177, "700 18px " + sans, "left", "ltr");
    label(data.date, 48, 197, "13px " + sans, "left", "ltr");
    if (!data.draft) {
      fill("#f7f3ed", 48, 216, 698, 93);
      label("بيانات الزبون والتوصيل", 730, 238, "700 14px " + sans);
      label("اسم الزبون: " + data.name, 730, 260, "14px " + sans, "right", "rtl", 340);
      label(data.phone, 64, 260, "14px " + sans, "left", "ltr", 160);
      label("رقم الموبايل", 234, 260, "13px " + sans, "left", "rtl", 120);
      label("المحافظة: " + data.governorate, 730, 280, "14px " + sans);
      label("العنوان: " + data.address.replace(/\s+/g, " "), 730, 300, "14px " + sans, "right", "rtl", 665);
    }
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
      label(data.saving ? "الإجمالي بعد الحسم (USD)" : "الإجمالي بالدولار الأميركي", 730, y + 21, "13px " + sans);
      if (data.saving) {
        label(data.savingLabel || holidayLabel, 405, y + 26, "13px " + sans, "center");
        label("−" + data.saving, 405, y + 49, "700 17px " + sans, "center", "ltr");
      }
      label(data.total, 730, y + 58, "700 32px " + sans, "right", "ltr");
      label("التوصيل مجاني", 64, y + 30, "700 16px " + sans, "left");
      label(data.draft ? "حسب منطقة التوصيل" : data.governorate === "دمشق" ? "خلال 24 ساعة داخل دمشق" : "خلال 7 أيام خارج دمشق", 64, y + 52, "13px " + sans, "left");
      const method = invoicePaymentMethod(data);
      const status = method === "sham-cash" || (!data.draft && method === "money-transfer") ? invoicePaymentStatus(data) : "";
      label(invoicePaymentLabel(data) + (status ? " · " + status : ""), 746, y + 98, "13px " + sans);
    }
    fill("#bea58b", 48, 1073, 698, 1);
    label("SAAD1910.COM", 48, 1094, "11px " + sans, "left", "ltr");
    label((page + 1) + " / " + pageCount, 746, 1094, "11px " + sans, "right", "ltr");
    const jpeg = await new Promise(resolve => canvas.toBlob(resolve, "image/jpeg", .91));
    if (!jpeg) throw new Error("Invoice rendering failed");
    pages.push(new Uint8Array(await jpeg.arrayBuffer()));
  }
  return {pages, pixelWidth:size.width * 2, pixelHeight:size.height * 2};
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

