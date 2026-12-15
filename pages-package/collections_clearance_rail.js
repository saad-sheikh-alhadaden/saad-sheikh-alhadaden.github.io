/* Back from a clearance product should also restore the horizontal swipe. */
(() => {
  const section = document.querySelector("#collections .clr-home");
  const rail = section?.querySelector(".clr-rail");
  if (!rail) return;
  const key = "saadClearanceRailPosition";
  section.addEventListener("click", event => {
    if (event.button !== 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (!(event.target instanceof Element) || !event.target.closest(".clr-card,.clr-show-all")) return;
    try {
      history.replaceState({...history.state, [key]: {
        left: rail.scrollLeft,
        width: rail.clientWidth
      }}, "");
    } catch { /* Browser history can be unavailable in a restricted frame. */ }
  });
  const restore = () => {
    const saved = history.state?.[key];
    if (!saved || !Number.isFinite(saved.left)) return;
    requestAnimationFrame(() => { if (rail.clientWidth === saved.width) rail.scrollLeft = saved.left; });
  };
  addEventListener("pageshow", restore);
})();
