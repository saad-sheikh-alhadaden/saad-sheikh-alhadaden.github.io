(() => {
  function syncScreen() {
    const model = document.documentElement.dataset.screen;
    if (new URLSearchParams(location.search).get('from') !== 'top-10' ||
        !model || document.getElementById(model)?.hidden) return;
    const back = document.getElementById('back');
    if (!back) return;
    const url = new URL('/', location.origin);
    url.searchParams.set('model', model);
    url.hash = 'top-10';
    back.href = url.href;
    back.textContent = 'للـ Top 10';
    back.setAttribute('aria-label','الرجوع إلى موديلات Top 10');
  }
  document.addEventListener('DOMContentLoaded', syncScreen);
  window.addEventListener('hashchange', syncScreen);
  window.addEventListener('pageshow', syncScreen);

  const jump = document.querySelector('#home .exhibition-jump');
  const cards = document.getElementById('home-exhibition-cards');
  if (jump && cards) jump.addEventListener('click', () => {
    const header = document.querySelector('.app > .top');
    const headerPosition = header && getComputedStyle(header).position;
    const inset = headerPosition === 'sticky' || headerPosition === 'fixed' ? header.getBoundingClientRect().height : 0;
    cards.style.scrollMarginTop = (inset + 12) + 'px';
    cards.focus({preventScroll:true});
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    cards.scrollIntoView({block:'start',behavior:reduced?'instant':'smooth'});
  });
})();
