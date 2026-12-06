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

  const viewer = document.getElementById('heritage-photo-viewer');
  if (viewer && typeof viewer.showModal === 'function') {
    const content = viewer.querySelector('.heritage-photo-content');
    const closePhoto = viewer.querySelector('.heritage-photo-close');
    let opener;
    document.addEventListener('click', event => {
      const button = event.target.closest?.('button[data-heritage-photo]');
      if (!button || viewer.open) return;
      const frame = button.querySelector('.heritage-mixer-frame') || button.querySelector('img');
      if (!frame) return;
      const src = button.querySelector('img');
      const width = Number(src.getAttribute('width'));
      const height = Number(src.getAttribute('height'));
      const clone = frame.cloneNode(true);
      for (const img of clone.matches('img') ? [clone] : clone.querySelectorAll('img')) img.loading = 'eager';
      content.dataset.mode = button.dataset.heritagePhoto;
      viewer.style.setProperty('--heritage-photo-ratio', String(width > 0 && height > 0 ? width / height : .8));
      content.replaceChildren(clone);
      opener = button;
      viewer.showModal();
    });
    closePhoto.addEventListener('click', () => viewer.close());
    viewer.addEventListener('close', () => {
      content.replaceChildren();
      opener?.focus({preventScroll:true});
      opener = undefined;
    });
  }
})();
