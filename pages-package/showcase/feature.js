(() => {
  const film = document.querySelector('.exhibition');
  if (!film) return;
  const home = film.closest('section');
  const cover = film.querySelector('.exhibition-cover');
  const video = film.querySelector('video');
  const close = film.querySelector('.film-close');
  const error = film.querySelector('.film-error');
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  let opened = false;
  let closedByVisitor = false;
  let resumeWhenVisible = false;

  function showCover(restoreFocus) {
    opened = false;
    resumeWhenVisible = false;
    video.pause();
    video.hidden = true;
    close.hidden = true;
    cover.hidden = false;
    if (restoreFocus) cover.focus({preventScroll: true});
  }

  function playFilm() {
    opened = true;
    resumeWhenVisible = false;
    error.hidden = true;
    if (!video.hasAttribute('src') || video.error) video.src = video.dataset.src;
    video.hidden = false;
    cover.hidden = true;
    close.hidden = false;
    video.play().catch(reason => {
      if (!opened || reason.name === 'AbortError') return;
      showCover(false);
      if (reason.name !== 'NotAllowedError') error.hidden = false;
    });
  }

  cover.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    playFilm();
    close.focus({preventScroll: true});
  });
  close.addEventListener('click', () => {
    closedByVisitor = true;
    showCover(true);
  });
  video.addEventListener('error', () => {
    showCover(document.activeElement === close || document.activeElement === video);
    error.hidden = false;
  });

  // Scrolling never pauses or rewinds the player. Resume the same position if
  // a mobile browser suspends playback while the screen is outside the viewport.
  video.addEventListener('pause', () => {
    const rect = video.getBoundingClientRect();
    if (opened && (rect.bottom <= 0 || rect.top >= innerHeight)) resumeWhenVisible = true;
  });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      if (home.hidden || closedByVisitor || reduceMotion.matches || entry.intersectionRatio < .25) return;
      if ((!opened && error.hidden) || resumeWhenVisible) playFilm();
    }, {threshold: .25}).observe(film.querySelector('.film-screen'));
  }

  function syncScreen() {
    if (home.hidden && opened && !video.paused) {
      resumeWhenVisible = true;
      video.pause();
    } else if (!home.hidden && resumeWhenVisible) {
      const rect = video.getBoundingClientRect();
      if (rect.bottom > 0 && rect.top < innerHeight) playFilm();
    }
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
  window.addEventListener('pagehide', () => {
    if (opened && !video.paused) {
      resumeWhenVisible = true;
      video.pause();
    }
  });
})();
