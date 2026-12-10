// The online offer opens early and ends after 10 December in Damascus (UTC+03:00).
const holidayStart = Date.parse("2026-12-03T17:00:00+03:00");
const holidaySpecialStart = Date.parse("2026-12-08T00:00:00+03:00");
const holidaySpecialEnd = Date.parse("2026-12-09T00:00:00+03:00");
const holidayFinalDayStart = Date.parse("2026-12-10T00:00:00+03:00");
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
      const continuation = banner.querySelector("[data-holiday-continues]");
      if (continuation) continuation.hidden = scoped || holidayRate !== 25;
      banner.parentElement.toggleAttribute("data-holiday-active", showBanner);
    }
    paintHolidayCards();
  }

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  function paintCountdown(now) {
    const lastDay = holidayRate === 20 && now >= holidayFinalDayStart && now < holidayEnd;
    const specialDay = holidayRate === 25 && now < holidaySpecialEnd;
    const deadline = lastDay ? holidayEnd : (specialDay ? holidaySpecialEnd : null);
    const total = deadline === null ? 0 : Math.ceil((deadline - now) / 1000);
    const units = [Math.floor(total / 3600), Math.floor(total / 60) % 60, total % 60];
    let visible = false;
    for (const banner of document.querySelectorAll("[data-holiday-banner]")) {
      let strip = banner.querySelector("[data-holiday-flip-strip]");
      if (deadline === null || banner.hidden || (specialDay && banner.hasAttribute("data-holiday-cap"))) {
        if (strip) strip.hidden = true;
        continue;
      }
      if (!strip) {
        const dateLine = banner.querySelector(".holiday-banner-date");
        if (!dateLine) continue;
        strip = document.createElement("div");
        strip.className = "holiday-countdown-strip";
        strip.setAttribute("data-holiday-flip-strip", "");
        strip.innerHTML = '<span class="holiday-countdown-label">ينتهي حسم اليوم خلال</span>' +
          '<div class="holiday-countdown-clock" role="timer" dir="ltr">' +
          ["ساعة", "دقيقة", "ثانية"].map(label =>
            '<span class="holiday-countdown-tile" aria-hidden="true"><span class="holiday-countdown-number"></span>' +
            '<small lang="ar" dir="rtl">' + label + '</small></span>').join("") + '</div>';
        dateLine.before(strip);
      }
      strip.hidden = false;
      visible = true;
      strip.querySelectorAll(".holiday-countdown-number").forEach((number, i) => {
        const digits = String(units[i]).padStart(2, "0");
        if (number.textContent === digits) return;
        const flip = number.textContent && !reduceMotion.matches;
        number.textContent = digits;
        if (flip && typeof number.animate === "function") {
          number.animate([
            { transform: "perspective(6rem) rotateX(-76deg)", opacity: .52 },
            { transform: "perspective(6rem) rotateX(0deg)", opacity: 1 }
          ], { duration: 250, easing: "cubic-bezier(.18,.7,.24,1)" });
        }
      });
      strip.querySelector("[role=timer]").setAttribute(
        "aria-label", units[0] + " ساعة و" + units[1] + " دقيقة و" + units[2] + " ثانية"
      );
    }
    return visible ? deadline - (total - 1) * 1000 : null;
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
    const next = [holidayStart, holidaySpecialStart, holidaySpecialEnd, holidayFinalDayStart, holidayEnd].find(time => time > now) ?? null;
    const nextSecond = paintCountdown(now);
    const wakeAt = Math.min(next ?? Infinity, nextSecond ?? Infinity);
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
