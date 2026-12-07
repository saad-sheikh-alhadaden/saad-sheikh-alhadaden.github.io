// The online offer opens early and ends after 10 December in Damascus (UTC+03:00).
const holidayStart = Date.parse("2026-12-03T17:00:00+03:00");
const holidayEnd = Date.parse("2026-12-11T00:00:00+03:00");
const holidayLabel = "حسم عيد تحرير سوريا (20%)";
const holidayPriceChange = "saad-holiday-price-change";
let holidayPricingActive = Date.now() >= holidayStart && Date.now() < holidayEnd;

function privateInvitationRate() {
  return window.saadInvitation?.rate() || 0;
}
function storefrontDiscount() {
  return Math.max(holidayPricingActive ? 20 : 0, privateInvitationRate());
}
function storefrontDiscountLabel() {
  return holidayPricingActive ? holidayLabel : `حسم الدعوة الخاصة (${privateInvitationRate()}%)`;
}
function holidayUnitPrice(price) {
  const discount = storefrontDiscount();
  return discount && Number.isFinite(price) ? Math.round(price * (100 - discount)) / 100 : price;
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

function paintHolidayUnitPrice(output, text, original) {
  const discounted = storefrontDiscount() && Number.isFinite(original) && original > 0;
  let note = output.nextElementSibling;
  if (!note?.matches(".holiday-product-note")) note = null;
  if (discounted) {
    if (!note) {
      note = document.createElement("small");
      note.className = "holiday-product-note";
      note.dir = "rtl";
      output.after(note);
    }
    const noteText = holidayPricingActive ? "حسم 20% بمناسبة عيد التحرير" : `حسم ${privateInvitationRate()}% بدعوة خاصة`;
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
  const rate = storefrontDiscount();
  for (const pair of document.querySelectorAll("[data-holiday-card-price]")) {
    if (!rate || Number(pair.dataset.holidayCardPrice) !== rate)
      pair.replaceWith(document.createTextNode(pair.querySelector("del").textContent));
  }
  if (!rate) return;
  for (const price of document.querySelectorAll(cardPrices)) {
    if (price.closest("#clearance, .saad-clearance-teaser")) continue;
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
        const pair = holidayMoneyPair(part, money(holidayUnitPrice(original)));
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
      banner.hidden = !holidayPricingActive;
      banner.parentElement.toggleAttribute("data-holiday-active", holidayPricingActive);
    }
    paintHolidayCards();
  }

  function refresh() {
    window.clearTimeout(timer);
    const now = Date.now();
    const active = now >= holidayStart && now < holidayEnd;
    if (active !== holidayPricingActive) {
      holidayPricingActive = active;
      onPriceChange();
      paint();
    }
    const next = now < holidayStart ? holidayStart : active ? holidayEnd : null;
    if (next !== null) timer = window.setTimeout(refresh, Math.min(next - now, 2147483647));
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
