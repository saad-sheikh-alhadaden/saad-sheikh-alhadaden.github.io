(() => {
  const back = document.getElementById('back');
  if (!back || !document.referrer) return;
  const previous = new URL(document.referrer);
  if (previous.origin !== location.origin) return;

  back.addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const target = new URL(back.href);
    const topTen = location.pathname === '/' && location.hash === '#top-10';
    if (!topTen && target.pathname !== '/collections/') return;
    if (previous.pathname === '/collections/' && history.length > 1) {
      event.preventDefault();
      history.back();
      return;
    }

    // Some product pages return to their section by opening a new history entry.
    if (target.pathname !== '/collections/') return;
    const key = 'saad-collections-return';
    try {
      const saved = JSON.parse(sessionStorage.getItem(key));
      if (saved?.path === location.pathname + location.hash && Number.isFinite(saved.top)) {
        sessionStorage.setItem(key, JSON.stringify({...saved, returning: true}));
      }
    } catch {}
  });
})();
