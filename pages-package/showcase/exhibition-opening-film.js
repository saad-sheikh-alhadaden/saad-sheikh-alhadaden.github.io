(() => {
  const button = document.querySelector(".exhibition-opening-play");
  if (!button) return;
  button.addEventListener("click", () => {
    const frame = document.createElement("iframe");
    frame.title = "الفيلم الافتتاحي لمعرض Project Syria 2026";
    frame.src = "https://www.youtube-nocookie.com/embed/069VBkGgUTU?autoplay=1&playsinline=1";
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    frame.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    frame.allowFullscreen = true;
    button.replaceWith(frame);
    frame.focus({preventScroll:true});
  }, {once:true});
})();
