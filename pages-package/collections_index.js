(() => {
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
    if (!event.target.closest('a[href]')) return;
    history.replaceState({...history.state, collectionIndexScroll: scrollY}, '');
  });

  window.addEventListener('pageshow', () => {
    updateCartCount();
    const top = history.state?.collectionIndexScroll;
    if (Number.isFinite(top)) requestAnimationFrame(() => scrollTo({top, behavior: 'instant'}));
  });
  window.addEventListener('storage', updateCartCount);
  updateCartCount();
})();
