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
  async function settings() {
    const s = await json("/exchange/settings.json");
    if (!Number.isSafeInteger(s.revision) || s.revision < 0 ||
        !(s.mode === "auto" || (s.mode === "manual" && validRate(s.rate)))) throw new Error("Invalid settings");
    return s;
  }
  async function quote(s) {
    if (s.mode === "manual") return s;
    const feed = await json("https://liraty.com/api/v1/latest?city=damascus");
    const rate = feed.usd_by_city?.find(c => c.city === "damascus")?.sell;
    const updated = Date.parse(feed.updated_at);
    const checked = Date.parse(feed.checked_at || feed.updated_at);
    const now = Date.now();
    if (feed.unit !== "new" || feed.demo === true || feed.city !== "damascus" || !validRate(rate) ||
        !Number.isFinite(updated) || !Number.isFinite(checked) || updated > checked + 300000 ||
        checked > now + 300000 || now - checked > 86400000) throw new Error("Unverified rate");
    return { mode: "auto", rate, updated };
  }
  function describe(q) {
    const prefix = "1 دولار = " + amount.format(q.rate) + " ليرة سورية جديدة";
    return q.mode === "manual" ? prefix + " · سعر المتجر" :
      prefix + " · مبيع دمشق · آخر تحديث " + damascusTime.format(q.updated) + " بتوقيت دمشق";
  }
  function local(usd, rate) {
    return new Intl.NumberFormat("ar-SY-u-nu-latn", { maximumFractionDigits: 2 }).format(usd * rate) + " ل.س جديدة";
  }
  return { settings, quote, describe, local, validRate };
})();
