/* Preserve old shared URLs for the moved clearance shortcut. */
(() => {
  function redirectOldClearance() {
    if (location.pathname === "/" && location.hash === "#clearance-preview") {
      location.replace("/collections/#clearance-preview");
    }
  }
  redirectOldClearance();
  addEventListener("hashchange", redirectOldClearance);
})();
