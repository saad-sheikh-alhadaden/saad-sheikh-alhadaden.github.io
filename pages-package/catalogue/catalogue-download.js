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

let catalogueDownloadPending = false;
document.addEventListener('click', async (event) => {
  const link = event.target.closest('a.download[download]');
  if (!link || link.origin !== location.origin ||
      !link.pathname.toLowerCase().endsWith('.pdf')) return;
  event.preventDefault();
  if (catalogueDownloadPending) return;

  catalogueDownloadPending = true;
  const parent = link.closest('dialog[open]') || document.body;
  const loading = showCatalogueLoading(parent, 'جارٍ تجهيز ملف PDF', true);
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 120000);

  try {
    const response = await fetch(link.href, { signal: controller.signal, cache: 'no-cache' });
    if (!response.ok) throw new Error('Catalogue download failed');
    const pdf = await response.blob();
    if (await pdf.slice(0, 5).text() !== '%PDF-') throw new Error('Invalid PDF');

    const url = URL.createObjectURL(pdf.type === 'application/pdf' ?
      pdf : new Blob([pdf], { type: 'application/pdf' }));
    const save = document.createElement('a');
    save.href = url;
    save.download = link.download || link.pathname.split('/').pop();
    save.hidden = true;
    document.body.append(save);
    try {
      save.click();
    } finally {
      save.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 60000);
    }
  } catch {
    const activeParent = parent.matches('dialog:not([open])') ? document.body : parent;
    showCatalogueError(activeParent, 'تعذّر تحميل الملف. حاول مرة أخرى.');
  } finally {
    window.clearTimeout(timeout);
    loading.remove();
    catalogueDownloadPending = false;
  }
});
