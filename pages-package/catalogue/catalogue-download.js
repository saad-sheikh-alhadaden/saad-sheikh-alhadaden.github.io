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

// Keep the catalogue underneath the iOS file sheet, including in standalone mode.
async function openFileSheet(link) {
  const panel = document.createElement('dialog');
  panel.className = 'file-sheet';
  panel.setAttribute('aria-label', 'تحميل ملف PDF');
  panel.innerHTML = '<button type="button" class="file-close" autofocus>× إغلاق</button><section><strong dir="ltr"></strong><p role="status">جارٍ تحميل الملف…</p><button type="button" class="file-save" disabled>حفظ أو مشاركة PDF</button></section>';
  const close = panel.querySelector('.file-close');
  const save = panel.querySelector('.file-save');
  const status = panel.querySelector('[role=status]');
  const controller = new AbortController();
  const x = window.scrollX, y = window.scrollY;
  panel.querySelector('strong').textContent = link.download;
  document.body.append(panel);
  panel.showModal();
  close.onclick = () => panel.close();
  panel.addEventListener('close', () => {
    controller.abort();
    panel.remove();
    link.focus({preventScroll:true});
    window.scrollTo(x,y);
  }, {once:true});
  const loading = showCatalogueLoading(panel.querySelector('section'), 'جارٍ تحميل الملف');
  try {
    const response = await fetch(link.href, {signal:controller.signal});
    if (!response.ok) throw new Error();
    const blob = await response.blob();
    if (await blob.slice(0,5).text() !== '%PDF-' || !panel.open) throw new Error();
    const file = new File([blob], link.download, {type:'application/pdf'});
    const share = {files:[file]};
    status.textContent = 'PDF · ' + (file.size / 1048576).toFixed(1) + ' MB';
    if (navigator.canShare?.(share)) {
      save.disabled = false;
      save.onclick = async () => {
        try { await navigator.share(share); }
        catch (error) { if (error.name !== 'AbortError') status.textContent = 'تعذّر حفظ الملف. حاول مجدداً.'; }
      };
    } else {
      const fallback = document.createElement('a');
      fallback.href = link.href;
      fallback.target = '_blank';
      fallback.rel = 'noopener';
      fallback.download = file.name;
      fallback.textContent = 'حفظ PDF';
      fallback.className = 'file-save';
      save.replaceWith(fallback);
    }
  } catch {
    if (!controller.signal.aborted) status.textContent = 'تعذّر تحميل الملف. أغلق النافذة وحاول مجدداً.';
  } finally { loading.remove(); }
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

  if (/iPad|iPhone|iPod/.test(navigator.userAgent) ||
      (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)) {
    event.preventDefault();
    openFileSheet(link);
    return;
  }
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
