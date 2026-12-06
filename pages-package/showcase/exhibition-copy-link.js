(() => {
  const button = document.querySelector(".exhibition-copy-link");
  const status = document.querySelector(".exhibition-copy-status");
  const canonical = document.querySelector('link[rel="canonical"]');
  if (!button || !status || !canonical) return;
  const url = canonical.href;
  let timer;

  function copySelection() {
    const field = document.createElement("textarea");
    field.value = url;
    field.readOnly = true;
    field.className = "exhibition-copy-scratch";
    document.body.append(field);
    try {
      field.focus({ preventScroll: true });
      field.select();
      field.setSelectionRange(0, url.length);
      return document.execCommand("copy");
    } catch {
      return false;
    } finally {
      field.remove();
      button.focus({ preventScroll: true });
    }
  }

  button.addEventListener("click", async () => {
    let copied = false;
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(url);
        copied = true;
      }
    } catch { /* Clipboard may be blocked in in-app browsers. */ }
    if (!copied) copied = copySelection();
    window.clearTimeout(timer);
    status.textContent = copied ? "اننسخ الرابط" : "";
    if (!copied) {
      window.prompt("انسخ رابط المعرض:", url);
      return;
    }
    timer = window.setTimeout(() => { status.textContent = ""; }, 2500);
  });
})();
