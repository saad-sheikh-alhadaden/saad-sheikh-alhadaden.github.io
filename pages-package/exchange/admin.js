(() => {
  const form = document.getElementById("rate-form");
  const mode = document.getElementById("mode");
  const rate = document.getElementById("rate");
  const retry = document.getElementById("reload");
  const feedback = document.getElementById("admin-feedback");
  const provider = document.getElementById("provider");
  let current;
  function fields() {
    const manual = mode.value === "manual";
    document.getElementById("manual-fields").hidden = !manual;
    rate.required = manual;
  }
  async function load() {
    retry.hidden = true;
    feedback.textContent = "";
    provider.hidden = true;
    try {
      current = await saadExchange.settings();
      mode.value = current.mode;
      rate.value = current.mode === "manual" ? String(current.rate) : "";
      fields();
      form.querySelector("fieldset").disabled = false;
      document.getElementById("active-mode").textContent = "الوضع المعتمد حالياً · " + (current.mode === "auto" ? "تلقائي" : "يدوي");
      const q = await saadExchange.quote(current);
      document.getElementById("active-rate").textContent = saadExchange.describe(q);
      provider.hidden = q.mode !== "auto";
    } catch {
      document.getElementById("active-rate").textContent = current ? "تعذّر جلب سعر السوق حالياً." : "تعذّر تحميل إعداد المتجر.";
      retry.hidden = false;
    }
  }
  mode.addEventListener("change", fields);
  retry.addEventListener("click", load);
  form.addEventListener("submit", e => {
    e.preventDefault();
    if (!current) return;
    let value = "auto";
    if (mode.value === "manual") {
      const input = rate.value.trim().replace(/[٠-٩]/g, d => String(d.charCodeAt(0) - 1632))
        .replace(/[۰-۹]/g, d => String(d.charCodeAt(0) - 1776)).replace("٫", ".");
      if (!/^\d{1,7}(\.\d{1,4})?$/.test(input) || !saadExchange.validRate(Number(input))) {
        feedback.textContent = "أدخل سعراً موجباً، بأربع منازل عشرية كحد أقصى.";
        rate.focus();
        return;
      }
      value = String(Number(input));
    }
    const revision = String(current.revision + 1).padStart(8, "0");
    const save = new URL("https://github.com/saad-sheikh-alhadaden/saad-sheikh-alhadaden.github.io/new/cloudflare-pages/pages-package/exchange/settings");
    save.searchParams.set("filename", revision + ".txt");
    save.searchParams.set("value", value + "\n");
    window.location.assign(save.href);
  });
  load();
})();
