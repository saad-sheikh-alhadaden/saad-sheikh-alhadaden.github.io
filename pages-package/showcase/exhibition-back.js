document.getElementById('back').addEventListener('click', event => {
  if (!document.referrer || history.length < 2) return;
  const from = new URL(document.referrer);
  if (from.origin === location.origin && from.pathname === '/') {
    event.preventDefault();
    history.back();
  }
});
