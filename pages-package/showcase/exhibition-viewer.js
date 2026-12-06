(() => {
  const viewer = document.getElementById("exhibition-viewer");
  if (!viewer || typeof viewer.showModal !== "function") return;
  const image = new Image();
  image.alt = "";
  viewer.append(image);
  const close = viewer.querySelector(".exhibition-viewer-close");
  const links = document.querySelectorAll(".exhibition-concept-art, .exhibition-team a, .exhibition-avatar-art, .exhibition-screen-grid a, .exhibition-finale-art");
  let previous, scrollX, scrollY;
  for (const link of links) {
    link.addEventListener("click", event => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || viewer.open) return;
      scrollX = window.scrollX; scrollY = window.scrollY;
      previous = link;
      image.alt = link.querySelector("img")?.alt || "";
      image.src = link.href;
      try { viewer.showModal(); } catch { return; }
      event.preventDefault();
      document.documentElement.classList.add("exhibition-viewer-open");
      close.focus({preventScroll:true});
    });
  }
  close.addEventListener("click", () => viewer.close());
  viewer.addEventListener("click", event => {
    if (event.target === viewer) viewer.close();
  });
  viewer.addEventListener("close", () => {
    document.documentElement.classList.remove("exhibition-viewer-open");
    image.removeAttribute("src");
    previous?.focus({preventScroll:true});
    if (window.scrollX !== scrollX || window.scrollY !== scrollY)
      window.scrollTo({left:scrollX,top:scrollY,behavior:"instant"});
  });
})();
