/* Keep the storefront back button on the actual same-tab browsing path. */
(() => {
  const backs = [...document.querySelectorAll("#back, [data-store-return]")];
  if (!backs.length || window !== window.top) return;
  const key = "saad-store-back-pending-v1";
  const nav = () => performance.getEntriesByType("navigation")[0]?.type;
  const route = () => location.pathname + location.search + location.hash;
  const page = value => {
    const url = new URL(value, location.origin);
    return url.origin === location.origin ? url.pathname + url.search : "";
  };
  const withoutHash = value => value.split("#")[0];
  const plain = e => e.button === 0 && !e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey;
  function setState(value) {
    try {
      history.replaceState({...history.state, saadStoreBack: value}, "");
      return true;
    } catch { return false; }
  }
  function remember(destination, anchor) {
    const state = history.state?.saadStoreBack;
    const search = document.getElementById("query");
    const path = route();
    const card = anchor?.closest("main, #result, #saved") && anchor.getClientRects().length ?
      {href: anchor.href, offset: anchor.getBoundingClientRect().top, width: innerWidth} : null;
    const position = {path, top: scrollY, card, search: search?.value || ""};
    if (!setState({...state, position})) return;
    try {
      sessionStorage.setItem(key, JSON.stringify({
        from: path, to: destination, at: Date.now(),
      }));
    } catch {}
  }
  function isDestination(expected, current) {
    if (expected === current) return true;
    if (!expected) return false;
    const wanted = new URL(expected, location.origin);
    // Old in-page product links are sometimes replaced by their canonical product URL.
    return Boolean(wanted.hash && /^#[a-z0-9-]+$/.test(wanted.hash) &&
      location.pathname === "/" + wanted.hash.slice(1) + "/" &&
      wanted.search === location.search && !location.hash);
  }
  function adopt(sameDocument) {
    const current = route();
    let pending;
    try { pending = JSON.parse(sessionStorage.getItem(key)); } catch {}
    if (!pending || Date.now() - pending.at > 15000 || pending.from === current) return;
    if (!isDestination(pending.to, current)) return;
    if (!sameDocument && (nav() !== "navigate" || !document.referrer ||
        page(document.referrer) !== withoutHash(pending.from))) return;
    if (sameDocument && withoutHash(pending.from) !== withoutHash(current)) return;
    if (setState({...history.state?.saadStoreBack, from: pending.from, destination: current, position: null})) {
      try { sessionStorage.removeItem(key); } catch {}
    }
  }
  let restoration = 0;
  function restore() {
    const run = ++restoration;
    const position = history.state?.saadStoreBack?.position;
    if (!position || position.path !== route() || !Number.isFinite(position.top)) return;
    const search = document.getElementById("query");
    if (search && (position.search || search.value !== position.search)) {
      search.value = position.search;
      search.dispatchEvent(new Event("input", {bubbles: true}));
    }
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (run !== restoration || position.path !== route()) return;
      const card = position.card?.width === innerWidth &&
        [...document.querySelectorAll("main a[href], #result a[href], #saved a[href]")]
          .find(a => a.href === position.card.href && a.getClientRects().length);
      const top = card ? scrollY + card.getBoundingClientRect().top - position.card.offset : position.top;
      scrollTo({top: Math.max(0, top), behavior: "instant"});
    }));
  }
  document.addEventListener("click", event => {
    if (!plain(event) || event.defaultPrevented) return;
    const anchor = event.target instanceof Element && event.target.closest("a[href]");
    if (!anchor || backs.includes(anchor) || anchor.download || (anchor.target && anchor.target !== "_self")) return;
    const url = new URL(anchor.href);
    if (url.origin !== location.origin ||
        !/^\/(?:[a-z0-9-]+\/)*$/i.test(url.pathname) ||
        /^\/(?:admin|assets)\//i.test(url.pathname) ||
        url.href === location.href) return;
    const to = url.pathname + url.search + url.hash;
    if (withoutHash(to) === withoutHash(route()) && url.hash) {
      const id = url.hash.slice(1);
      const panel = document.getElementById(id);
      // A section heading or an in-page anchor is not a new storefront screen.
      if (panel && !panel.matches("main > section")) return;
    }
    remember(to, anchor);
  });

  // Run before the older per-section back handlers. A direct/shared URL still
  // uses its own safe section fallback, never an unrelated browser entry.
  for (const back of backs) back.addEventListener("click", event => {
    if (!plain(event) || event.defaultPrevented || history.length < 2) return;
    const state = history.state?.saadStoreBack;
    if (!state?.from || !state.destination ||
        new URL(state.destination, location.origin).pathname !== location.pathname ||
        new URL(state.destination, location.origin).hash !== location.hash) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    history.back();
  }, true);

  adopt(false);
  addEventListener("pageshow", e => {
    if (e.persisted || nav() === "back_forward") restore();
    else if (location.pathname === "/" && location.hash === "#clearance-preview") {
      requestAnimationFrame(() => requestAnimationFrame(() => {
        if (location.hash !== "#clearance-preview") return;
        const teaser = document.getElementById("clearance-preview");
        if (!teaser?.getClientRects().length) return;
        const header = document.querySelector("header.top");
        const top = scrollY + teaser.getBoundingClientRect().top -
          Math.max(0, header?.getBoundingClientRect().bottom || 0) - 16;
        scrollTo({top: Math.max(0, top), behavior: "instant"});
      }));
    }
  });
  addEventListener("popstate", () => { adopt(true); restore(); });
  addEventListener("hashchange", () => { adopt(true); restore(); });
})();
