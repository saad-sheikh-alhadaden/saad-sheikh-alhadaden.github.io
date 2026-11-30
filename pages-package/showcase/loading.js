(() => {
  const root = document.documentElement;
  const pending = 'link[data-store-style][media="print"]';
  const openingHome = location.pathname === '/' && !location.hash &&
    performance.getEntriesByType('navigation')[0]?.type !== 'back_forward';
  let parsed = false;
  let introComplete = !openingHome;
  let navigationTimer;
  let fallbackTimer;

  function hide() {
    clearTimeout(navigationTimer);
    clearTimeout(fallbackTimer);
    root.removeAttribute('data-store-loading');
  }

  function finish() {
    if (introComplete && parsed && !document.querySelector(pending)) hide();
  }

  function onStyle(event) {
    const link = event.target;
    if (link instanceof HTMLLinkElement && link.matches(pending)) {
      link.media = 'all';
      finish();
    }
  }

  root.setAttribute('data-store-loading', '');
  if (openingHome) {
    root.setAttribute('data-store-intro', '');
    // Start the minimum duration after the browser has had a chance to paint.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      setTimeout(() => {
        introComplete = true;
        root.removeAttribute('data-store-intro');
        finish();
      }, 3000);
    }));
  }
  document.addEventListener('load', onStyle, true);
  document.addEventListener('error', onStyle, true);
  document.addEventListener('DOMContentLoaded', () => {
    parsed = true;
    for (const link of document.querySelectorAll(pending)) {
      if (link.sheet) link.media = 'all';
    }
    finish();
  }, {once: true});
  fallbackTimer = setTimeout(() => {
    for (const link of document.querySelectorAll(pending)) link.media = 'all';
    parsed = true;
    finish();
  }, 8000);

  window.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey ||
        event.shiftKey || event.altKey || !(event.target instanceof Element)) return;
    const link = event.target.closest('a[href]');
    if (!link || link.hasAttribute('download') || (link.target && link.target !== '_self') ||
        link.origin !== location.origin || !link.pathname.endsWith('/') ||
        (link.pathname === location.pathname && link.search === location.search)) return;
    clearTimeout(navigationTimer);
    navigationTimer = setTimeout(() => {
      root.setAttribute('data-store-loading', '');
      fallbackTimer = setTimeout(hide, 8000);
    }, 150);
  });
  window.addEventListener('pageshow', event => { if (event.persisted) hide(); });
  window.addEventListener('pagehide', hide);
  window.addEventListener('hashchange', hide);
})();
