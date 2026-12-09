(() => {
  const edge = "https://rclmncdvyyvuebzxxrdj.supabase.co/functions/v1/saad-private-invitation";
  const key = "saad-invitation-v1";
  const signal = "saad-private-invitation-change";
  const publicStart = Date.parse("2026-12-03T17:00:00+03:00");
  const publicEnd = Date.parse("2026-12-11T00:00:00+03:00");
  const publicOffer = (now = Date.now()) => now >= publicStart && now < publicEnd;
  const pausedCopy = "الدعوات الخاصة بتعود بعد انتهاء العرض العام.";
  const valid = value => value && [10, 20].includes(value.rate) &&
    typeof value.token === "string" && value.token.length <= 384 &&
    Number.isFinite(value.expiresAt) && value.expiresAt > Date.now();
  let active;
  let timer;
  try {
    const saved = JSON.parse(sessionStorage.getItem(key) || "null");
    if (valid(saved)) active = saved;
  } catch {}
  function update(value) {
    active = valid(value) ? value : undefined;
    window.clearTimeout(timer);
    try {
      if (active) sessionStorage.setItem(key, JSON.stringify(active));
      else sessionStorage.removeItem(key);
    } catch {}
    if (active) timer = window.setTimeout(() => update(), Math.max(0, active.expiresAt - Date.now()));
    window.dispatchEvent(new Event(signal));
  }
  async function post(data) {
    const response = await fetch(edge, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(data),
      signal: AbortSignal.timeout(10000),
      cache: "no-store",
    });
    if (!response.ok) {
      const error = new Error("Invitation unavailable");
      error.status = response.status;
      throw error;
    }
    return response.json();
  }
  const api = Object.freeze({
    signal,
    rate: () => !publicOffer() && valid(active) ? active.rate : 0,
    tokenForInvoice: () => !publicOffer() && valid(active) ? active.token : null,
    clear: () => update(),
    async activate(code) {
      if (publicOffer()) {
        const error = new Error("Invitation paused");
        error.status = 409;
        throw error;
      }
      const issued = await post({action: "activate", code});
      if (!valid(issued)) throw new Error("Invitation not issued");
      update(issued);
    },
    async verifyOrder(items) {
      if (publicOffer() || !valid(active)) return null;
      const verified = await post({action: "quote", token: active.token, items});
      if (!Number.isSafeInteger(verified.total) || !Array.isArray(verified.lines)) throw new Error("Invalid quote");
      return verified;
    },
  });
  window.saadInvitation = api;
  if (active) window.dispatchEvent(new Event(signal));
  if (active) timer = window.setTimeout(() => update(), Math.max(0, active.expiresAt - Date.now()));
  document.addEventListener("visibilitychange", () => { if (!document.hidden && active && !valid(active)) update(); });
  const control = document.querySelector("[data-saad-invite]");
  const panel = document.getElementById("saad-invitation-panel");
  if (!control || !panel) return;
  const trigger = control.querySelector("button");
  const title = control.querySelector("[data-invite-status]");
  const form = panel.querySelector("form");
  const input = form.elements.code;
  const submit = form.querySelector('button[type="submit"]');
  const message = panel.querySelector("[data-invite-message]");
  const remove = panel.querySelector("[data-invite-remove]");
  let pauseTimer;
  function paint() {
    window.clearTimeout(pauseTimer);
    const now = Date.now();
    const paused = publicOffer(now);
    const next = now < publicStart ? publicStart : paused ? publicEnd : null;
    if (next !== null) pauseTimer = window.setTimeout(paint, Math.min(next - now, 2147483647));
    const rate = api.rate();
    trigger.disabled = paused;
    if (paused) {
      title.textContent = "الدعوات الخاصة بعد العرض العام";
      trigger.textContent = "متوقّفة مؤقتاً";
      trigger.setAttribute("aria-label", pausedCopy);
      if (panel.open) panel.close();
      remove.hidden = true;
      return;
    }
    title.textContent = rate ? "حسمك الخاص مفعّل" : "دعوة خاصة من SAAD";
    trigger.textContent = rate ? rate + "%" : "تفعيل الكود";
    trigger.setAttribute("aria-label", rate ? ("إدارة الدعوة المفعّلة، " + rate + "%") : "تفعيل كود الدعوة الخاصة");
    control.toggleAttribute("data-invite-active", Boolean(rate));
    remove.hidden = !rate;
  }
  trigger.addEventListener("click", () => {
    input.value = "";
    message.textContent = "";
    panel.showModal();
  });
  panel.querySelector("[data-invite-close]").addEventListener("click", () => panel.close());
  panel.addEventListener("close", () => { input.value = ""; trigger.focus({preventScroll: true}); });
  remove.addEventListener("click", () => { api.clear(); panel.close(); });
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const code = input.value.trim();
    if (!code || submit.disabled) return;
    submit.disabled = true;
    message.textContent = "جارٍ التحقق…";
    try {
      await api.activate(code);
      panel.close();
    } catch (error) {
      message.textContent = error.status === 409 ? pausedCopy : error.status === 401 ? "الرمز غير صحيح. تأكّد من كتابته." :
        error.status === 429 ? "محاولات كثيرة. جرّب بعد شوي." : "تعذّر التحقق. جرّب مرة تانية.";
    } finally { submit.disabled = false; }
  });
  window.addEventListener(signal, paint);
  window.addEventListener("pageshow", paint);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) paint(); });
  paint();
})();
