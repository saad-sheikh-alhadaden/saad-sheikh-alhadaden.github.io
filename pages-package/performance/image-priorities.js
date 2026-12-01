// The first gallery frame can be selected by a hash, color, or mirror control.
(() => {
  const main = document.querySelector('.app > main');
  if (!main) return;
  let previous = [];
  let queued = false;
  function refresh() {
    queued = false;
    const screen = main.querySelector(':scope > section:not([hidden])');
    if (!screen) return;
    const featured = screen.querySelector('.product-image > img, [data-mirror-gallery]:not([hidden]) [data-mirror-photo]');
    const candidates = new Set(featured ? [featured] : []);
    const rail = main.querySelector('.java-gallery-selector:not([hidden])');
    for (const root of [rail, screen]) {
      if (!root || candidates.size >= 4) continue;
      for (const image of root.querySelectorAll('img')) {
        if (image.closest('[hidden],dialog:not([open])') || !image.getClientRects().length) continue;
        candidates.add(image);
        if (candidates.size === 4) break;
      }
    }
    for (const image of previous) {
      if (candidates.has(image)) continue;
      image.removeAttribute('fetchpriority');
      image.loading = 'lazy';
    }
    for (const image of candidates) {
      image.removeAttribute('loading');
      image.fetchPriority = 'high';
    }
    previous = [...candidates];
  }
  previous = [...main.querySelectorAll('img[fetchpriority="high"]')];
  function schedule() {
    if (!queued) { queued = true; queueMicrotask(refresh); }
  }
  new MutationObserver(records => {
    if (records.some(r => r.type === 'attributes' ||
        [...r.addedNodes, ...r.removedNodes].some(n => n.nodeType === 1 && (n.matches('img') || n.querySelector('img'))))) schedule();
  }).observe(main, {subtree:true, childList:true, attributes:true, attributeFilter:['hidden']});
  refresh();
})();
