// The December 2026 public campaign is retired. Private invitation pricing remains.
const holidayPriceChange = "saad-holiday-price-change";
function holidayPriceAtRate(price, rate) {
  return rate && Number.isFinite(price) ? Math.round(price * (100 - rate)) / 100 : price;
}

function privateInvitationRate() {
  return window.saadInvitation?.rate() || 0;
}
function storefrontDiscount() {
  return privateInvitationRate();
}
function holidayRateForProduct(product, rate = storefrontDiscount()) {
  if (product?.finalClearancePrice) return 0;
  return Math.min(rate, product?.maxDiscountRate ?? 100);
}
function storefrontDiscountLabel(items) {
  const rates = new Set(items.map(product => holidayRateForProduct(product)).filter(Boolean));
  const label = "حسم الدعوة الخاصة";
  return rates.size === 1 ? `${label} (${[...rates][0]}%)` : label;
}
function holidayUnitPrice(price, product) {
  return holidayPriceAtRate(price, holidayRateForProduct(product));
}

function holidaySavings(original, total) {
  return storefrontDiscount() ? Math.round((original - total) * 100) / 100 : 0;
}

function holidayMoneyPair(original, current) {
  const pair = document.createElement("span");
  pair.className = "holiday-price-pair";
  pair.dir = "rtl";
  const before = document.createElement("del");
  const after = document.createElement("strong");
  before.dir = "ltr";
  after.dir = "ltr";
  before.textContent = original;
  after.textContent = current;
  pair.append(after, before);
  return pair;
}

function paintHolidayUnitPrice(output, text, original, product) {
  const rate = holidayRateForProduct(product);
  const discounted = rate && Number.isFinite(original) && original > 0;
  let note = output.nextElementSibling;
  if (!note?.matches(".holiday-product-note")) note = null;
  if (discounted) {
    if (!note) {
      note = document.createElement("small");
      note.className = "holiday-product-note";
      note.dir = "rtl";
      output.after(note);
    }
    const noteText = `حسم ${rate}% بدعوة خاصة`;
    if (note.textContent !== noteText) {
      const [beforePercent, rateText, afterPercent] = noteText.split(/(\d+%)/);
      const percent = document.createElement("bdi");
      percent.dir = "ltr";
      percent.textContent = rateText;
      note.replaceChildren(beforePercent, percent, afterPercent);
    }
    const before = money(original);
    if (output.firstElementChild?.matches(".holiday-price-pair") &&
        output.querySelector("del").textContent === before &&
        output.querySelector("strong").textContent === text) return;
    output.replaceChildren(holidayMoneyPair(before, text));
  } else {
    note?.remove();
    if (output.firstElementChild || output.textContent !== text) output.textContent = text;
  }
}

function paintHolidayCards() {
  const cardPrices = "main :is(.mixer-product-copy, .java-finish-copy, .aura-finish-copy, .concealed-accessory-price, .jacuzzi-card-price, .velato-card, .toilet-matching-product)";
  function cardRate(node) {
    if (node.closest("#clearance, .saad-clearance-teaser")) return 0;
    const base = storefrontDiscount();
    const href = node.closest("a[href]")?.href;
    const path = href ? new URL(href).pathname : "";
    if (noDiscountPaths.has(path)) return 0;
    return jacuzziDiscountPaths.has(path) ? Math.min(base, jacuzziDiscountCap) : base;
  }
  for (const pair of document.querySelectorAll("[data-holiday-card-price]")) {
    const rate = cardRate(pair);
    if (!rate || Number(pair.dataset.holidayCardPrice) !== rate)
      pair.replaceWith(document.createTextNode(pair.querySelector("del").textContent));
  }
  if (!storefrontDiscount()) return;
  for (const price of document.querySelectorAll(cardPrices)) {
    const rate = cardRate(price);
    if (!rate) continue;
    const walker = document.createTreeWalker(price, NodeFilter.SHOW_TEXT);
    const amounts = [];
    while (walker.nextNode()) {
      const node = walker.currentNode;
      if (!node.parentElement.closest(".holiday-price-pair") && /\$\d/.test(node.data)) amounts.push(node);
    }
    for (const node of amounts) {
      const fragment = document.createDocumentFragment();
      for (const part of node.data.split(/(\$\d+(?:,\d{3})*(?:\.\d+)?)/g)) {
        if (!part.startsWith("$")) {
          fragment.append(part);
          continue;
        }
        const original = Number(part.slice(1).replaceAll(",", ""));
        if (!Number.isFinite(original) || original <= 0) {
          fragment.append(part);
          continue;
        }
        const pair = holidayMoneyPair(part, money(holidayPriceAtRate(original, rate)));
        pair.dataset.holidayCardPrice = String(rate);
        fragment.append(pair);
      }
      node.replaceWith(fragment);
    }
  }
}

function installHolidayOffer(onPriceChange = () => {}) {
  const refresh = () => {
    onPriceChange();
    paintHolidayCards();
  };
  window.addEventListener("saad-private-invitation-change", refresh);
  paintHolidayCards();
}
