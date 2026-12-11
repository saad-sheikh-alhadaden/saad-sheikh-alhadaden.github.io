(() => {
  const trigger = document.querySelector('[data-saad-assistant-open]');
  const dialog = document.querySelector('#saad-customer-assistant');
  if (!trigger || !dialog || typeof dialog.showModal !== 'function') return;
  const frame = dialog.querySelector('iframe');
  const close = dialog.querySelector('button');
  trigger.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.defaultPrevented) return;
    if (!frame.hasAttribute('src')) frame.setAttribute('src', '/assistant/');
    if (!dialog.open) dialog.showModal();
    event.preventDefault();
  });
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => trigger.focus({preventScroll:true}));
  // A narrowly scoped message from the same-origin chat lets its X close the sheet.
  window.addEventListener('message', event => {
    if (event.origin===location.origin && event.source===frame.contentWindow && event.data==='saad-assistant-close' && dialog.open) dialog.close();
  });
})();
