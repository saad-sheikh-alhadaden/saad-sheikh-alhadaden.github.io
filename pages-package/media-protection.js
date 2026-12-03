// Limit built-in media saving controls without blocking document downloads,
// navigation, gallery gestures, text selection or assistive technology.
(() => {
  const visual = element => element instanceof Element && element.closest("img, video");
  const visualLink = element => element instanceof Element && element.closest("a:has(img), a:has(video)");
  let imageLink = null;

  document.addEventListener("pointerdown", event => {
    imageLink = visual(event.target) ? visualLink(event.target) : null;
  }, true);
  document.addEventListener("contextmenu", event => {
    if (visual(event.target)) event.preventDefault();
  }, true);
  document.addEventListener("dragstart", event => {
    if (visual(event.target) || event.target === imageLink) event.preventDefault();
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
