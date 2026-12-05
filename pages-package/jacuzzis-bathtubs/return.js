(() => {
  const grid = document.querySelector(".jacuzzi-models");
  if (!grid) return;
  const key = "saad-jacuzzi-list-position";
  const modelPath = card => new URL(card.href, location.href).pathname;

  grid.addEventListener("click", event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const card = event.target.closest("a.mixer-product");
    if (!card || !grid.contains(card)) return;
    try {
      sessionStorage.setItem(key, JSON.stringify({
        path: modelPath(card),
        top: card.getBoundingClientRect().top,
        width: window.innerWidth,
      }));
    } catch {}
  });

  function restore() {
    const model = new URLSearchParams(location.search).get("model");
    if (!model || !/^[a-z0-9-]+$/.test(model)) return;
    const path = "/" + model + "/";
    const card = Array.from(grid.querySelectorAll("a.mixer-product")).find(link => modelPath(link) === path);
    if (!card) return;
    let position;
    try { position = JSON.parse(sessionStorage.getItem(key)); } catch {}
    const bounds = card.getBoundingClientRect();
    card.focus({preventScroll: true});
    if (position?.path === path && position.width === window.innerWidth && Number.isFinite(position.top)
        && position.top < window.innerHeight && position.top + bounds.height > 0) {
      window.scrollBy({top: bounds.top - position.top, behavior: "instant"});
    } else {
      card.scrollIntoView({block: "center", behavior: "instant"});
    }
  }

  window.addEventListener("pageshow", () => requestAnimationFrame(restore));
})();
