function addInvoiceImageLinks(container, pages, name, urls, className, summaryLabel) {
  pages.forEach((bytes, index) => {
    const suffix = pages.length === 1 ? "" : "-" + (index + 1);
    const file = new File([bytes], name + suffix + ".jpg", {type:"image/jpeg"});
    const link = document.createElement("a");
    const url = URL.createObjectURL(file);
    urls.push(url);
    link.className = className;
    link.href = url;
    link.download = file.name;
    link.textContent = summaryLabel ? (pages.length === 1 ? summaryLabel : summaryLabel + " · صفحة " + (index + 1))
      : (pages.length === 1 ? "حفظ الصورة" : "حفظ صورة الصفحة " + (index + 1));
    link.addEventListener("click", event => {
      if (!navigator.canShare?.({files:[file]})) return;
      event.preventDefault();
      navigator.share({files:[file]}).catch(error => {
        if (error.name === "AbortError") return;
        const fallback = document.createElement("a");
        fallback.href = url;
        fallback.download = file.name;
        container.append(fallback);
        fallback.click();
        fallback.remove();
      });
    });
    container.append(link);
  });
}

const invoiceDelivery = document.getElementById("invoice-delivery");
const invoiceStatus = document.getElementById("invoice-delivery-status");
const invoiceDownload = document.getElementById("invoice-download");
const invoiceImageOptions = document.getElementById("invoice-image-options");
const invoiceFileOptions = document.getElementById("invoice-file-options");
const invoiceInstructions = document.getElementById("invoice-ready-instructions");
const invoiceShareStatus = document.getElementById("invoice-share-status");
const invoiceWhatsApp = document.getElementById("invoice-whatsapp");
const invoiceReadyNumber = document.getElementById("invoice-ready-number");
document.getElementById("invoice-delivery-close").addEventListener("click", () => invoiceDelivery.close());
invoiceDelivery.addEventListener("close", () => sendOrder.focus({preventScroll:true}));
let invoiceRequest;
let preparedInvoice;
let invoiceLinkState;
const invoiceUrls = [];
const invoiceRetry = document.getElementById("invoice-link-retry");

function invoiceWhatsAppUrl(invoice, link) {
  const text = [
    "مرحباً فريق SAAD،",
    "أودّ تأكيد طلبي من متجركم.",
    "",
    "رقم الفاتورة: " + invoice.number,
    "إجمالي الطلب: " + invoice.total,
    "طريقة الدفع: " + invoicePaymentLabel(invoice),
    "محافظة التوصيل: " + invoice.governorate,
    ...(invoicePaymentMethod(invoice) === "money-transfer" ? ["يرجى تزويدي بتفاصيل الحوالة المالية قبل الدفع."] : []),
    "",
    "الفاتورة بالسعر المثبّت من المتجر (الرابط صالح 7 أيام):",
    link,
  ].join("\n");
  const url = new URL("https://wa.me/963944881127");
  url.searchParams.set("text",text);
  return url.href;
}

async function prepareInvoiceLink() {
  const state = invoiceLinkState;
  if (!state || state.pending || !preparedInvoice) return;
  state.pending = true;
  invoiceRetry.hidden = true;
  invoiceShareStatus.textContent = "جارٍ تجهيز رابط الفاتورة الآمن…";
  try {
    state.packet ||= await encryptInvoiceForLink(preparedInvoice);
    if (state !== invoiceLinkState) return;
    const {id,payload,url,receiptAccess} = state.packet;
    const result = await invoiceLinkCall({op:"create-v2",id,payload,receiptAccess,serial:state.serial,requestId:state.requestId,
      ...state.order,expected:state.expected});
    if (state !== invoiceLinkState) return;
    if (!result?.created || !result.verified) throw new Error("Invoice link unavailable");
    state.whatsAppUrl = invoiceWhatsAppUrl(preparedInvoice,url);
    invoiceWhatsApp.disabled = false;
    invoiceShareStatus.textContent = "";
  } catch {
    if (state === invoiceLinkState) {
      invoiceShareStatus.textContent = "ما قدرنا نثبّت رابط الفاتورة. جرّب مرة تانية، أو ارجع للسلة وراجع السعر.";
      invoiceRetry.hidden = false;
    }
  } finally { state.pending = false; }
}

invoiceRetry.addEventListener("click",prepareInvoiceLink);
invoiceWhatsApp.addEventListener("click", () => {
  const draftUrl = invoiceLinkState?.whatsAppUrl;
  if (!preparedInvoice || !draftUrl) return;
  if (JSON.stringify(cartInvoiceData()) !== invoiceRequest?.version) {
    invalidateInvoiceDelivery();
    invoiceStatus.textContent = "تغيّر الطلب. اضغط لتجهيز الفاتورة المحدّثة.";
    return;
  }
  // Keep the invoice link and its key out of automatic analytics link_url.
  (function () { window.dataLayer?.push(arguments); })("event","click",{
    outbound:true,link_domain:"wa.me",link_url:"https://wa.me/963944881127",link_id:"invoice-whatsapp",
  });
  window.open(draftUrl,"_blank","noopener,noreferrer");
});

async function prepareInvoiceDelivery() {
  updatePaymentNote();
  const snapshot = cartInvoiceData();
  if (!snapshot.paymentMethod) {
    invoiceStatus.textContent = "اختار شام كاش أو حوالة مالية قبل تجهيز الفاتورة.";
    paymentControls.querySelector('input[value="sham-cash"]').focus();
    return;
  }
  const version = JSON.stringify(snapshot);
  if (preparedInvoice && invoiceRequest?.version === version) {
    invoiceDelivery.showModal();
    return;
  }
  if (!invoiceRequest || invoiceRequest.version !== version) {
    invalidateInvoiceDelivery();
    invoiceRequest = {version, id: crypto.randomUUID()};
  }
  invoiceStatus.textContent = "جارٍ تجهيز الفاتورة…";
  sendOrder.disabled = true;
  try {
    const order = {
      items: cart.map(item => ({sku:itemProduct(item),variant:item.color,qty:item.qty})),
      token:window.saadInvitation?.tokenForInvoice?.() ?? null,
      governorate:snapshot.governorate,
      paymentMethod:snapshot.paymentMethod,
    };
    const quote = (await invoiceLinkCall({op:"quote-v2",...order}))?.receipt;
    const expected = snapshot.items.map(item => Math.round(item.amount * 100 / item.quantity));
    if (!quote || !Array.isArray(quote.items) || quote.items.length !== order.items.length ||
        quote.total !== snapshot.items.reduce((sum,item) => sum + Math.round(item.amount * 100),0) ||
        quote.items.some((line,i)=>line.unit!==expected[i]||line.sku!==order.items[i].sku||
          line.variant!==order.items[i].variant||line.qty!==order.items[i].qty) ||
        JSON.stringify(cartInvoiceData()) !== version) {
      invoiceStatus.textContent = "تعذّر تثبيت السعر الحالي. راجع السلة وجرّب من جديد.";
      return;
    }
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
    const invoice = applyInvoiceReceipt({...snapshot, number, date, draft:false}, {...quote,serial});
    const {pages, pixelWidth, pixelHeight} = await makeInvoicePages(invoice);
    if (JSON.stringify(cartInvoiceData()) !== version) {
      invoiceStatus.textContent = "تغيّر الطلب. اضغط لتجهيز الفاتورة المحدّثة.";
      return;
    }
    const pdf = invoicePdf(pages, pixelWidth, pixelHeight);
    const pdfUrl = URL.createObjectURL(pdf);
    invoiceUrls.push(pdfUrl);
    invoiceDownload.href = pdfUrl;
    invoiceDownload.download = number + ".pdf";
    addInvoiceImageLinks(invoiceImageOptions, pages, number, invoiceUrls, "action");
    preparedInvoice = invoice;
    invoiceLinkState = {serial, requestId:invoiceRequest.id, order, expected};
    invoiceReadyNumber.textContent = number;
    invoiceInstructions.textContent = "افتح محادثة الشركة مباشرةً. الرسالة فيها رقم الطلب ورابط الفاتورة، والحفظ اختياري.";
    if (invoicePaymentMethod(invoice) === "sham-cash") {
      invoiceInstructions.textContent += " أرفق إيصال التحويل في المحادثة نفسها.";
    } else if (invoicePaymentMethod(invoice) === "money-transfer") {
      invoiceInstructions.textContent += " اطلب تفاصيل الحوالة من الشركة قبل الدفع.";
    }
    prepareInvoiceLink();
    invoiceStatus.textContent = "";
  } catch {
    invoiceStatus.textContent = "تعذّر تجهيز الفاتورة. جرّب مرة ثانية.";
  } finally {
    sendOrder.disabled = false;
  }
  if (preparedInvoice) invoiceDelivery.showModal();
}

function invalidateInvoiceDelivery() {
  if (!preparedInvoice) return;
  if (invoiceDelivery.open) invoiceDelivery.close();
  for (const url of invoiceUrls.splice(0)) URL.revokeObjectURL(url);
  preparedInvoice = undefined;
  invoiceDownload.removeAttribute("href");
  invoiceImageOptions.replaceChildren();
  invoiceLinkState = undefined;
  invoiceWhatsApp.disabled = true;
  invoiceRetry.hidden = true;
  invoiceShareStatus.textContent = "";
  invoiceFileOptions.open = false;
}
document.getElementById("checkout").addEventListener("input", event => {
  if (!invoiceDelivery.contains(event.target)) invalidateInvoiceDelivery();
});
