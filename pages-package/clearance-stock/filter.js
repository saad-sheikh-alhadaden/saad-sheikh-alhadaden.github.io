(() => {
  const panel = document.getElementById("clearance");
  const picker = panel?.querySelector("[data-clearance-filter]");
  const gallery = panel?.querySelector("[data-clearance-gallery]");
  if (!picker || !gallery) return;
  const cards = Array.from(gallery.querySelectorAll("[data-clearance-kind]"));
  const status = panel.querySelector("[data-clearance-status]");
  const apply = (announce = false) => {
    const kind = picker.value;
    let visible = 0;
    for (const card of cards) {
      card.hidden = kind !== "all" && !card.dataset.clearanceKind.split(" ").includes(kind);
      if (!card.hidden) visible++;
    }
    if (announce && status) {
      status.textContent = `${picker.selectedOptions[0].textContent}: ${visible} قطعة`;
    }
  };
  picker.addEventListener("change", () => apply(true));
  window.addEventListener("pageshow", () => apply());
  apply();
  picker.closest("[data-clearance-picker]").hidden = false;
})();
