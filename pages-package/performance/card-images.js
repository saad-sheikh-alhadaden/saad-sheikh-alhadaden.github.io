// Queue gallery photos as the shopper approaches them, including carousel copies.
(() => {
  const panel = document.querySelector('[data-deferred-card-images]');
  if (!panel) return;
  const selector = 'img[data-deferred-card-src]';
  const observed = new WeakSet();

  function load(image) {
    image.loading = 'eager';
    image.src = image.dataset.deferredCardSrc;
    delete image.dataset.deferredCardSrc;
  }

  const carousel = panel.querySelector('.kitchen-marquee');
  const observer = 'IntersectionObserver' in window ? new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      if (!isIntersecting) continue;
      observer.unobserve(target);
      load(target);
    }
  }, {rootMargin: '340px 0px', scrollMargin: '0px 220px'}) : null;

  function observeImages() {
    for (const image of panel.querySelectorAll(selector)) {
      if (observed.has(image)) continue;
      observed.add(image);
      if (observer) observer.observe(image);
      else load(image);
    }
  }

  observeImages();
  if (carousel) new MutationObserver(observeImages).observe(carousel, {childList:true});
})();
