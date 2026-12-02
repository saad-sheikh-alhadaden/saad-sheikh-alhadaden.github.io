(() => {
  const returnKey = 'saad-collections-return';
  const count = document.getElementById('cart-count');

  function updateCartCount() {
    try {
      const items = JSON.parse(localStorage.getItem('saad-cobra-cart') || '[]');
      count.textContent = String(Array.isArray(items) ? items.reduce((total, item) =>
        Number.isSafeInteger(item?.qty) && item.qty > 0 ? total + item.qty : total, 0) : 0);
    } catch {
      count.textContent = '0';
    }
  }

  document.getElementById('collections').addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest('a[href]');
    if (!link) return;
    const top = scrollY;
    history.replaceState({...history.state, collectionIndexScroll: top}, '');
    try {
      sessionStorage.setItem(returnKey, JSON.stringify({path: link.pathname + link.hash, top}));
    } catch {}
  });

  window.addEventListener('pageshow', () => {
    updateCartCount();
    let top = history.state?.collectionIndexScroll;
    try {
      const saved = JSON.parse(sessionStorage.getItem(returnKey));
      if (saved?.returning && !Number.isFinite(top)) top = saved.top;
      sessionStorage.removeItem(returnKey);
    } catch {}
    if (Number.isFinite(top)) requestAnimationFrame(() => scrollTo({top, behavior: 'instant'}));
  });
  window.addEventListener('storage', updateCartCount);
  updateCartCount();
})();
