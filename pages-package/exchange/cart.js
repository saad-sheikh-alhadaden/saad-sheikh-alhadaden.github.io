const currencyBox = document.querySelector("#cart-currency");
const currencySelect = currencyBox.querySelector("select");
const currencyStatus = currencyBox.querySelector("[role=status]");
const creditLink = currencyBox.querySelector("a");
const retryRate = currencyBox.querySelector("button");
let cartQuote = saadExchange.cached();
let lastQuoteCheck = 0;
let currencyRequest = 0;

function cartMoney(usd) {
  return currencySelect.value === "syp" && cartQuote ? saadExchange.local(usd, cartQuote.rate) : money(usd);
}

async function updateCartCurrency() {
  const request = ++currencyRequest;
  lastQuoteCheck = Date.now();
  const showLocal = currencySelect.value === "syp";
  cartQuote = showLocal ? (cartQuote || saadExchange.cached()) : null;
  function paint(note = "") {
    creditLink.hidden = cartQuote?.mode !== "auto";
    currencyStatus.textContent = [cartQuote && saadExchange.describe(cartQuote), note].filter(Boolean).join(" · ");
    renderCart();
  }
  retryRate.hidden = true;
  paint(showLocal ? (cartQuote ? "جارٍ التحقق من التحديث" : "عم نتحقّق من سعر الصرف…") : "");
  if (!showLocal) return;
  try {
    const setting = await saadExchange.settings();
    if (request !== currencyRequest) return;
    if (cartQuote?.revision !== setting.revision || cartQuote?.mode !== setting.mode) {
      cartQuote = saadExchange.cached(setting);
      paint("جارٍ التحقق من التحديث");
    }
    const q = await saadExchange.quote(setting);
    if (request !== currencyRequest) return;
    cartQuote = q;
    paint();
  } catch {
    if (request !== currencyRequest) return;
    retryRate.hidden = false;
    paint(cartQuote ? "آخر سعر محفوظ · تعذّر التحديث" : "سعر الصرف غير متاح حالياً. الأسعار المعروضة بالدولار.");
  }
}

currencySelect.addEventListener("change", () => {
  try { sessionStorage.setItem("saad-cart-currency", currencySelect.value); } catch {}
  try { localStorage.setItem("saad-cart-currency", currencySelect.value); } catch {}
  updateCartCurrency();
});
retryRate.addEventListener("click", updateCartCurrency);
try {
  if ((localStorage.getItem("saad-cart-currency") || sessionStorage.getItem("saad-cart-currency")) === "syp") currencySelect.value = "syp";
} catch {}
function refreshVisibleCartRate() {
  if (currencySelect.value === "syp" && !document.hidden && !document.getElementById("cart").hidden &&
      Date.now() - lastQuoteCheck >= 300000) updateCartCurrency();
}
new MutationObserver(refreshVisibleCartRate).observe(document.getElementById("cart"), {
  attributes: true, attributeFilter: ["hidden"]
});
document.addEventListener("visibilitychange", refreshVisibleCartRate);
window.addEventListener("pageshow", refreshVisibleCartRate);
setInterval(refreshVisibleCartRate, 60000);

function cartQuantityControls(item, index, product) {
  const group = document.createElement("div");
  group.className = "cart-quantity";
  group.setAttribute("role", "group");
  group.setAttribute("aria-label", `كمية ${product.name}، ${itemColorLabel(product, item.color)}`);

  const label = document.createElement("span");
  label.textContent = "الكمية";
  const value = document.createElement("bdi");
  value.textContent = String(item.qty);

  function step(delta, symbol, label) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.cartQuantityChange = String(delta);
    button.textContent = symbol;
    button.setAttribute("aria-label", label);
    button.disabled = item.qty + delta < 1 || !Number.isSafeInteger(item.qty + delta);
    button.addEventListener("click", () => {
      const next = item.qty + delta;
      if (next < 1 || !Number.isSafeInteger(next)) return;
      const restoreFocus = document.activeElement === button;
      item.qty = next;
      persistCart();
      renderCart();
      if (restoreFocus) {
        const updated = document.querySelectorAll("#cart-items .cart-line")[index];
        const same = updated.querySelector(`[data-cart-quantity-change="${delta}"]`);
        (same.disabled ? updated.querySelector(".cart-quantity button:not(:disabled)") : same)
          ?.focus({preventScroll: true});
      }
    });
    return button;
  }

  group.append(label, step(-1, "−", "إنقاص الكمية"), value, step(1, "+", "زيادة الكمية"));
  return group;
}
