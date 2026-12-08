// The online offer opens early and ends after 10 December in Damascus (UTC+03:00).
const holidayStart = Date.parse("2026-12-03T17:00:00+03:00");
const holidaySpecialStart = Date.parse("2026-12-08T00:00:00+03:00");
const holidaySpecialEnd = Date.parse("2026-12-09T00:00:00+03:00");
const holidayEnd = Date.parse("2026-12-11T00:00:00+03:00");
const holidayLabel = "حسم عيد تحرير سوريا";
const holidayPriceChange = "saad-holiday-price-change";
function publicHolidayRate(now = Date.now()) {
  if (now < holidayStart || now >= holidayEnd) return 0;
  return now >= holidaySpecialStart && now < holidaySpecialEnd ? 25 : 20;
}
let holidayRate = publicHolidayRate();
let holidayPricingActive = holidayRate > 0;
function holidayPriceAtRate(price, rate) {
  return rate && Number.isFinite(price) ? Math.round(price * (100 - rate)) / 100 : price;
}

function privateInvitationRate() {
  return window.saadInvitation?.rate() || 0;
}
function storefrontDiscount() {
  return holidayRate || privateInvitationRate();
}
function holidayRateForProduct(product, rate = storefrontDiscount()) {
  if (product?.finalClearancePrice) return 0;
  return Math.min(rate, product?.maxDiscountRate ?? 100);
}
function storefrontDiscountLabel(items) {
  const rates = new Set(items.map(product => holidayRateForProduct(product)).filter(Boolean));
  const label = holidayPricingActive ? holidayLabel : "حسم الدعوة الخاصة";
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
    const noteText = holidayPricingActive ? `حسم ${rate}% بمناسبة عيد التحرير` : `حسم ${rate}% بدعوة خاصة`;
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
  let timer;
  function paint() {
    for (const banner of document.querySelectorAll("[data-holiday-banner]")) {
      const showBanner = holidayPricingActive && !banner.hasAttribute("data-holiday-excluded");
      banner.hidden = !showBanner;
      const percent = banner.querySelector(".holiday-banner-percent");
      const scoped = banner.hasAttribute("data-holiday-cap");
      if (percent && holidayRate) percent.textContent = Math.min(holidayRate, Number(banner.dataset.holidayCap || 100)) + "%";
      const today = banner.querySelector("[data-holiday-today]");
      const continuation = banner.querySelector("[data-holiday-continues]");
      if (today) today.hidden = scoped || holidayRate !== 25;
      if (continuation) continuation.hidden = scoped || holidayRate !== 25;
      banner.parentElement.toggleAttribute("data-holiday-active", showBanner);
    }
    paintHolidayCards();
  }

  function paintCountdown(now) {
    if (holidayRate !== 25 || now >= holidaySpecialEnd) return null;
    const remaining = holidaySpecialEnd - now;
    const minutes = Math.ceil(remaining / 60000);
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    const digits = value => String(value).padStart(2, "0");
    for (const today of document.querySelectorAll(
      "[data-holiday-banner]:not([hidden]) [data-holiday-today]:not([hidden])"
    )) {
      let amount = today.querySelector("[data-holiday-countdown]");
      if (!amount) {
        amount = document.createElement("bdi");
        amount.dir = "ltr";
        amount.setAttribute("data-holiday-countdown", "");
        amount.setAttribute("role", "timer");
        today.replaceChildren("باقي على نهاية حسم اليوم · ", amount);
      }
      amount.textContent = digits(hours) + ":" + digits(mins);
      amount.setAttribute("aria-label", hours + " ساعة و" + mins + " دقيقة");
    }
    return holidaySpecialEnd - (minutes - 1) * 60000;
  }

  function refresh() {
    window.clearTimeout(timer);
    const now = Date.now();
    const rate = publicHolidayRate(now);
    if (rate !== holidayRate) {
      holidayRate = rate;
      holidayPricingActive = rate > 0;
      onPriceChange();
      paint();
    }
    const next = [holidayStart, holidaySpecialStart, holidaySpecialEnd, holidayEnd].find(time => time > now) ?? null;
    const nextMinute = paintCountdown(now);
    const wakeAt = Math.min(next ?? Infinity, nextMinute ?? Infinity);
    if (Number.isFinite(wakeAt)) {
      timer = window.setTimeout(refresh, Math.min(wakeAt - now, 2147483647));
    }
  }

  window.addEventListener("saad-private-invitation-change", () => {
    onPriceChange();
    paint();
  });
  paint();
  refresh();
  window.addEventListener("pageshow", refresh);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
}
