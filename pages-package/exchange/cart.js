const currencyBox = document.querySelector("#cart-currency");
const currencySelect = currencyBox.querySelector("select");
const currencyStatus = currencyBox.querySelector("[role=status]");
const creditLink = currencyBox.querySelector("a");
const retryRate = currencyBox.querySelector("button");
let cartQuote = null;
let lastQuoteCheck = 0;
let currencyRequest = 0;

function cartMoney(usd) {
  return currencySelect.value === "syp" && cartQuote ? saadExchange.local(usd, cartQuote.rate) : money(usd);
}

async function updateCartCurrency() {
  const request = ++currencyRequest;
  lastQuoteCheck = Date.now();
  cartQuote = null;
  creditLink.hidden = true;
  retryRate.hidden = true;
  currencyStatus.textContent = "";
  renderCart();
  if (currencySelect.value !== "syp") return;
  currencyStatus.textContent = "عم نتحقّق من سعر الصرف…";
  try {
    const q = await saadExchange.quote(await saadExchange.settings());
    if (request !== currencyRequest) return;
    cartQuote = q;
    currencyStatus.textContent = saadExchange.describe(q);
    creditLink.hidden = q.mode !== "auto";
  } catch {
    if (request !== currencyRequest) return;
    currencyStatus.textContent = "سعر الصرف غير متاح حالياً. الأسعار المعروضة بالدولار.";
    retryRate.hidden = false;
  }
  renderCart();
}

currencySelect.addEventListener("change", () => {
  try { sessionStorage.setItem("saad-cart-currency", currencySelect.value); } catch {}
  updateCartCurrency();
});
retryRate.addEventListener("click", updateCartCurrency);
try {
  if (sessionStorage.getItem("saad-cart-currency") === "syp") currencySelect.value = "syp";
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
