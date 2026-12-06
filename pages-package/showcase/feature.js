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
  const picker = document.getElementById('home-exhibition-picker');
  if (jump && picker && typeof picker.showModal === 'function') {
    const close = picker.querySelector('.exhibition-picker-close');
    jump.addEventListener('click', () => {
      if (!picker.open) picker.showModal();
    });
    close.addEventListener('click', () => picker.close());
    picker.addEventListener('close', () => jump.focus({preventScroll:true}));
  }
})();
