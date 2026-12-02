(() => {
  const back = document.getElementById('back');
  if (!back || !document.referrer || history.length < 2) return;
  const previous = new URL(document.referrer);
  if (previous.origin !== location.origin || previous.pathname !== '/collections/') return;

  back.addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const target = new URL(back.href);
    const topTen = location.pathname === '/' && location.hash === '#top-10';
    if (!topTen && target.pathname !== '/collections/') return;
    event.preventDefault();
    history.back();
  });
})();
