(() => {
  const trigger = document.querySelector('[data-saad-assistant-open]');
  const dialog = document.querySelector('#saad-customer-assistant');
  if (!trigger || !dialog || typeof dialog.showModal !== 'function') return;
  const frame = dialog.querySelector('iframe');
  const close = dialog.querySelector('button');
  const loading = dialog.querySelector('[data-saad-chat-loading]');
  const status = dialog.querySelector('[data-saad-chat-status]');
  if (!frame || !close || !loading || !status) return;
  let timer;
  let ready = false;
  function showUnavailable() {
    if (ready) return;
    status.textContent = 'إذا ما فتحت المحادثة هون، افتحها من الرابط تحت.';
  }
  frame.addEventListener('load', () => {
    try { ready = Boolean(frame.contentDocument?.querySelector('#chat #q')); }
    catch { ready = false; }
    if (ready) {
      const insideClose = frame.contentDocument?.querySelector('#close');
      if (insideClose) insideClose.hidden = true;
      frame.contentDocument?.querySelector('#mic')?.setAttribute('hidden', '');
      // Brand the embedded header only; the conversation UI and direct link stay intact.
      const chat = frame.contentDocument?.querySelector('#chat');
      const heading = chat?.querySelector('header h1');
      if (heading) {
        const brand = heading.ownerDocument.createElement('bdi');
        brand.lang = 'en';
        brand.dir = 'ltr';
        brand.textContent = 'SAAD AI';
        heading.replaceChildren(brand);
        chat.setAttribute('aria-label', 'دردشة SAAD AI');
      }
      try {
        const chatAssets = document.querySelector('link[href*="/customer-assistant-entry-"][rel="stylesheet"]');
        if (typeof installSaadShowerPhotos === 'function')
          installSaadShowerPhotos(frame, SAAD_ACCESSORY_PHOTOS, chatAssets?.href);
      } catch { /* Leave the ordinary chat available if enhancement is unavailable. */ }
      window.clearTimeout(timer);
      loading.hidden = true;
      frame.hidden = false;
    } else if (dialog.open) {
      showUnavailable();
    }
  });
  trigger.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.defaultPrevented) return;
    if (!dialog.open) dialog.showModal();
    if (!ready) {
      window.clearTimeout(timer);
      frame.hidden = true;
      loading.hidden = false;
      status.textContent = 'عم تفتح المحادثة…';
      frame.setAttribute('src', '/assistant/');
      timer = window.setTimeout(showUnavailable, 5500);
    }
    event.preventDefault();
  });
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => {
    window.clearTimeout(timer);
    trigger.focus({preventScroll:true});
  });
  window.addEventListener('message', event => {
    if (event.origin===location.origin && event.source===frame.contentWindow && event.data==='saad-assistant-close' && dialog.open) dialog.close();
  });
})();
