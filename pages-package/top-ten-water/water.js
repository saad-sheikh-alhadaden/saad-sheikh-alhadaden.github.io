(() => {
  const selector = ".top-water-entry > img[data-water-motion]";
  if (!("IntersectionObserver" in window) || !("matchMedia" in window)) return;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  if (reduced.matches) return;
  const played = new Map();
  const observer = new IntersectionObserver((entries, instance) => {
    for (const {target, isIntersecting, intersectionRatio} of entries) {
      if (!isIntersecting || intersectionRatio < .6 || reduced.matches) continue;
      const image = target.querySelector(selector);
      instance.unobserve(target);
      if (!image) continue;
      const still = image.getAttribute("src");
      played.set(image, still);
      image.addEventListener("error", () => { if (image.getAttribute("src") !== still) image.src = still; }, {once: true});
      image.src = image.dataset.waterMotion; // The file plays a single time; the link never waits.
    }
  }, {threshold: .6});
  document.querySelectorAll(selector).forEach(image => observer.observe(image.parentElement));
  reduced.addEventListener?.("change", event => {
    if (!event.matches) return;
    observer.disconnect();
    for (const [image, still] of played) image.src = still;
  });
})();
