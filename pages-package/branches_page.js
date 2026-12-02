(() => {
  const priorScreen = location.hash.slice(1);
  if (priorScreen && priorScreen !== 'contact') {
    location.replace('/' + location.hash);
    return;
  }

  const back = document.getElementById('back');
  back.addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (!document.referrer || history.length < 2) return;
    const previous = new URL(document.referrer);
    if (previous.origin !== location.origin || previous.pathname === location.pathname) return;
    event.preventDefault();
    history.back();
  });

  const count = document.getElementById('cart-count');
  function updateCartCount() {
    try {
      const items = JSON.parse(localStorage.getItem('saad-cobra-cart') || '[]');
      if (!Array.isArray(items)) return;
      count.textContent = String(items.reduce((total, item) =>
        Number.isSafeInteger(item?.qty) && item.qty > 0 ? total + item.qty : total, 0));
    } catch {
      count.textContent = '0';
    }
  }
  window.addEventListener('pageshow', updateCartCount);
  window.addEventListener('storage', updateCartCount);
  updateCartCount();
})();
