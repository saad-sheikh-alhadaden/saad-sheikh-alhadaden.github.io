function showCatalogueLoading(parent, label, fullPage = false) {
  const loading = document.createElement('div');
  loading.className = 'catalogue-loading';
  loading.classList.toggle('catalogue-loading--download', fullPage);
  loading.setAttribute('role', 'status');
  loading.setAttribute('aria-label', label);
  parent.append(loading);
  return loading;
}

function showCatalogueError(parent, message) {
  const error = document.createElement('p');
  error.className = 'catalogue-error';
  error.setAttribute('role', 'alert');
  error.textContent = message;
  parent.append(error);
  window.setTimeout(() => error.remove(), 6000);
}

// Let the original user tap activate the attachment link, including inside a modal.
const transfers = new Map();
const worker = navigator.serviceWorker;
if (worker) {
  worker.register('catalogue-transfer.js').catch(() => {});
  worker.addEventListener('message', event => {
    const { id, phase } = event.data || {};
    const transfer = transfers.get(id);
    if (!transfer) return;
    if (phase === 'receiving') {
      clearTimeout(transfer.timer);
    } else if (phase === 'finished' || phase === 'failed') {
      transfer.finish(phase === 'failed');
    }
  });
}

document.addEventListener('click', event => {
  const link = event.target.closest('a.download[download]');
  if (!link || link.origin !== location.origin || event.defaultPrevented ||
      event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;

  const parent = link.closest('dialog[open]') || document.body;
  const loading = showCatalogueLoading(parent, 'جارٍ تنزيل ملف PDF', true);
  const url = new URL(link.href);
  const id = crypto.randomUUID();
  const transfer = {
    finish(failed) {
      clearTimeout(transfer.timer);
      transfers.delete(id);
      loading.remove();
      if (failed) showCatalogueError(parent, 'تعذّر تحميل الملف. حاول مرة أخرى.');
    }
  };
  if (worker?.controller) {
    const original = link.href;
    url.searchParams.set('transfer', id);
    link.href = url.href;
    setTimeout(() => { if (link.href === url.href) link.href = original; }, 0);
  }
  transfers.set(id, transfer);
  // Some browsers handle attachments entirely in their native download manager.
  transfer.timer = setTimeout(() => transfer.finish(false), 1800);
});
