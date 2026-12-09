const invoiceLinkEndpoint = "https://rclmncdvyyvuebzxxrdj.supabase.co/functions/v1/saad-invoice-link";
const invoiceLanding = "https://saad1910.com/order-invoice/";
const invoiceShareKeyPattern = /^([0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12})\.([A-Za-z0-9_-]{43})$/;

function encodeInvoiceLinkBytes(bytes) {
  let s = "";
  for (let i = 0; i < bytes.length; i += 8192) {
    s += String.fromCharCode(...bytes.subarray(i, i + 8192));
  }
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function decodeInvoiceLinkBytes(value) {
  return Uint8Array.from(atob(value.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0));
}

async function invoiceLinkCall(data) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 12000);
  try {
    const response = await fetch(invoiceLinkEndpoint, {
      method:"POST", cache:"no-store", credentials:"omit", referrerPolicy:"no-referrer",
      headers:{Authorization:"Bearer " + invoicePublicKey, apikey:invoicePublicKey, "Content-Type":"application/json"},
      body:JSON.stringify(data), signal:controller.signal,
    });
    if (response.status === 404) return null;
    if (!response.ok) throw new Error("Invoice link unavailable");
    return response.json();
  } finally { clearTimeout(timeout); }
}

async function invoiceReceiptAccess(encodedKey) {
  const digest = await crypto.subtle.digest("SHA-256",new TextEncoder().encode("saad-invoice-receipt-access:v2:" + encodedKey));
  return encodeInvoiceLinkBytes(new Uint8Array(digest));
}

async function encryptInvoiceForLink(invoice) {
  const id = crypto.randomUUID();
  const rawKey = crypto.getRandomValues(new Uint8Array(32));
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const key = await crypto.subtle.importKey("raw", rawKey, "AES-GCM", false, ["encrypt"]);
  // Only encrypted invoice data leaves the checkout. The key stays in the URL fragment.
  const snapshot = {...invoice, items:invoice.items.map(({name,option,quantity,price,subtotal,image}) =>
    ({name,option,quantity,price,subtotal,image}))};
  const plain = new TextEncoder().encode(JSON.stringify(snapshot));
  if (plain.length > 96000) throw new Error("Invoice too large");
  const cipher = new Uint8Array(await crypto.subtle.encrypt({
    name:"AES-GCM",iv,additionalData:new TextEncoder().encode(id)
  }, key, plain));
  const packed = new Uint8Array(iv.length + cipher.length);
  packed.set(iv);
  packed.set(cipher,iv.length);
  const encodedKey = encodeInvoiceLinkBytes(rawKey);
  return {id,payload:encodeInvoiceLinkBytes(packed),receiptAccess:await invoiceReceiptAccess(encodedKey),
    url:invoiceLanding + "#" + id + "." + encodedKey};
}

async function decryptInvoiceFromLink(id, encodedKey, payload) {
  if (typeof payload !== "string" || payload.length > 131072) throw new Error("Invalid invoice");
  const packed = decodeInvoiceLinkBytes(payload);
  const key = await crypto.subtle.importKey("raw", decodeInvoiceLinkBytes(encodedKey), "AES-GCM", false, ["decrypt"]);
  const plain = await crypto.subtle.decrypt({
    name:"AES-GCM",iv:packed.subarray(0,12),additionalData:new TextEncoder().encode(id)
  }, key, packed.subarray(12));
  const snapshot = JSON.parse(new TextDecoder().decode(plain));
  if (!snapshot || snapshot.draft !== false || !/^SAAD-\d{6,}$/.test(snapshot.number) ||
      !Array.isArray(snapshot.items) || snapshot.items.length === 0) throw new Error("Invalid invoice");
  return snapshot;
}
