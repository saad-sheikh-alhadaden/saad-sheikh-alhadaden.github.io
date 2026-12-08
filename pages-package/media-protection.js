// Limit built-in media saving controls without blocking document downloads,
// navigation, gallery gestures, text selection or assistive technology.
(() => {
  const protectedPhoto = "img[data-personal-photo], .exhibition-page img, #exhibition-viewer img";
  const protectedControls = "button:has(img[data-personal-photo]), .exhibition-page :is(a, button):has(img)";
  const protectedVisual = element => element instanceof Element &&
    element.closest(protectedPhoto + ", " + protectedControls + ", video");
  let imageLink = null;

  document.addEventListener("pointerdown", event => {
    imageLink = protectedVisual(event.target) ? event.target.closest("a") : null;
  }, true);
  document.addEventListener("contextmenu", event => {
    if (protectedVisual(event.target)) event.preventDefault();
  }, true);
  document.addEventListener("dragstart", event => {
    if (protectedVisual(event.target) || event.target === imageLink) event.preventDefault();
  }, true);

  const updateVideo = video => {
    if (video.controlsList) video.controlsList.add("nodownload");
  };
  const updateVideos = node => {
    if (!(node instanceof Element)) return;
    if (node instanceof HTMLVideoElement) updateVideo(node);
    node.querySelectorAll("video").forEach(updateVideo);
  };
  updateVideos(document.documentElement);
  new MutationObserver(records => {
    for (const record of records) for (const node of record.addedNodes) updateVideos(node);
  }).observe(document.body, {subtree:true, childList:true});
})();
