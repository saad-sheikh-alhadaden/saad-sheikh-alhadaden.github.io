const saadExchange = (() => {
  const amount = new Intl.NumberFormat("ar-SY-u-nu-latn", { maximumFractionDigits: 4 });
  const damascusTime = new Intl.DateTimeFormat("ar-SY", {
    timeZone: "Asia/Damascus", dateStyle: "medium", timeStyle: "short"
  });

  async function json(url) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 8000);
    try {
      const res = await fetch(url, { signal: controller.signal, credentials: "omit", cache: "no-store", referrerPolicy: "no-referrer" });
      if (!res.ok) throw new Error("Rate unavailable");
      return await res.json();
    } finally {
      clearTimeout(timer);
    }
  }

  function validRate(n) {
    return Number.isFinite(n) && n > 0 && n <= 1000000;
  }
  const publishedSetting = __STORE_EXCHANGE_SETTING__;
  let lastSetting = publishedSetting;

  function cached(setting = lastSetting) {
    return validRate(setting.rate) ? setting : null;
  }

  async function settings() {
    try {
      const s = await json("/exchange/settings.json");
      if (!Number.isSafeInteger(s.revision) || s.revision < 0 || !validRate(s.rate) ||
          !(s.mode === "manual" || (s.mode === "auto" && Number.isFinite(s.updated) && s.updated > 0))) {
        throw new Error("Invalid settings");
      }
      if (s.revision > lastSetting.revision ||
          (s.revision === lastSetting.revision && (s.updated ?? 0) >= (lastSetting.updated ?? 0))) {
        lastSetting = s;
      }
    } catch {
      if (!cached()) throw new Error("Rate unavailable");
    }
    return lastSetting;
  }

  async function quote(s) {
    return s;
  }

  function describe(q) {
    const prefix = "1 دولار = " + amount.format(q.rate) + " ليرة سورية جديدة";
    return q.mode === "manual" ? prefix + " · سعر المتجر" :
      prefix + " · مبيع دمشق · السعر المعتمد منذ " + damascusTime.format(q.updated) + " بتوقيت دمشق";
  }
  function local(usd, rate) {
    return new Intl.NumberFormat("ar-SY-u-nu-latn", { maximumFractionDigits: 2 }).format(usd * rate) + " ل.س جديدة";
  }
  return { settings, quote, describe, local, validRate, cached };
})();
