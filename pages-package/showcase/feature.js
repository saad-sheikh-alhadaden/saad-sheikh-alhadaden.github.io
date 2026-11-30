(() => {
  const film = document.querySelector('.exhibition');
  if (!film) return;
  const button = film.querySelector('button');
  const video = film.querySelector('video');
  const error = film.querySelector('.film-error');
  function retry() {
    video.hidden = true;
    button.hidden = false;
    error.hidden = false;
    button.focus({preventScroll: true});
  }
  button.addEventListener('click', () => {
    video.src = video.dataset.src;
    button.hidden = true;
    error.hidden = true;
    video.hidden = false;
    video.focus({preventScroll: true});
    video.play().catch(reason => {
      if (reason.name !== 'AbortError' && reason.name !== 'NotAllowedError') retry();
    });
  });
  video.addEventListener('error', retry);
  video.addEventListener('ended', () => {
    video.hidden = true;
    button.hidden = false;
    button.focus({preventScroll: true});
  });

  function syncScreen() {
    if (film.closest('section').hidden && !video.paused) video.pause();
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
  window.addEventListener('pagehide', () => video.pause());
})();
