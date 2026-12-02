(() => {
  const root = document.documentElement;
  const pending = 'link[data-store-style][media="print"]';
  const openingSource = document.querySelector('meta[name="saad-opening-video"]')?.content;
  const internalReferrer = document.referrer.startsWith(location.origin + '/');
  const introKey = 'saad-opening-seen';
  let introSeen = false;
  try {
    introSeen = sessionStorage.getItem(introKey) === '1';
  } catch {
    // The referrer and navigation checks still work when storage is disabled.
  }
  const openingHome = openingSource && location.pathname === '/' && !location.hash &&
    !internalReferrer && !introSeen &&
    performance.getEntriesByType('navigation')[0]?.type !== 'back_forward';
  let parsed = false;
  let introComplete = !openingHome;
  let navigationTimer;
  let fallbackTimer;
  let openingVideo;
  let openingTimer;

  function closeOpening() {
    clearTimeout(openingTimer);
    root.removeAttribute('data-store-intro');
    root.removeAttribute('data-store-film-playing');
    if (openingVideo) {
      openingVideo.pause();
      openingVideo.remove();
      openingVideo = null;
    }
  }

  function hide() {
    clearTimeout(navigationTimer);
    clearTimeout(fallbackTimer);
    root.removeAttribute('data-store-loading');
    closeOpening();
  }

  function finish() {
    if (introComplete && parsed && !document.querySelector(pending + ':not([data-store-nonblocking])')) hide();
  }

  function completeOpening() {
    introComplete = true;
    closeOpening();
    finish();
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
    try {
      sessionStorage.setItem(introKey, '1');
    } catch {
      // The intro can still play on the first direct visit.
    }
    root.setAttribute('data-store-intro', '');
    // Start the minimum duration after the browser has had a chance to paint.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (!introComplete) openingTimer = setTimeout(completeOpening, 3000);
    }));
  }
  if (openingHome) {
    document.addEventListener('click', event => {
      if (event.target instanceof Element && event.target.closest('.saad-opening-skip')) {
        completeOpening();
      }
    });
  }
  document.addEventListener('load', onStyle, true);
  document.addEventListener('error', onStyle, true);
  document.addEventListener('DOMContentLoaded', () => {
    parsed = true;
    for (const link of document.querySelectorAll(pending)) {
      if (link.sheet) link.media = 'all';
    }
    finish();
    if (root.hasAttribute('data-store-intro') &&
        !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      openingVideo = document.createElement('video');
      openingVideo.className = 'saad-opening-film';
      openingVideo.setAttribute('aria-hidden', 'true');
      openingVideo.muted = true;
      openingVideo.defaultMuted = true;
      openingVideo.playsInline = true;
      openingVideo.addEventListener('playing', () => {
        if (root.hasAttribute('data-store-intro')) root.setAttribute('data-store-film-playing', '');
      }, {once: true});
      openingVideo.src = openingSource;
      document.body.append(openingVideo);
      openingVideo.play().catch(() => {}); // Keep the opening poster if autoplay is blocked.
    }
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
