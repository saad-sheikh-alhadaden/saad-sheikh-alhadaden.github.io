const catalogueDownloads = new Map();

document.addEventListener('click', async (event) => {
  const link = event.target.closest('a.download');
  if (!link || !navigator.share || !navigator.canShare) return;

  if (new URL(link.href).pathname.endsWith('/SAAD-JAVA-MIX.pdf')) return;

  const url = link.href;
  const name = new URL(url).pathname.split('/').pop();
  const options = { type: 'application/pdf' };
  if (!navigator.canShare({ files: [new File([], name, options)] })) return;

  event.preventDefault();
  const ready = catalogueDownloads.get(url);
  if (ready instanceof File) {
    try {
      await navigator.share({ files: [ready] });
    } catch (error) {
      if (error.name !== 'AbortError' && link.href === url) {
        link.textContent = 'أعد محاولة الحفظ';
      }
    }
    return;
  }
  if (ready) return;

  link.textContent = 'جارٍ تجهيز الملف…';
  const pending = fetch(url).then(async (response) => {
    if (!response.ok) throw new Error('Catalogue download failed');
    return new File([await response.blob()], name, options);
  });
  catalogueDownloads.set(url, pending);
  try {
    catalogueDownloads.set(url, await pending);
    if (link.href === url) link.textContent = 'حفظ PDF';
  } catch {
    catalogueDownloads.delete(url);
    if (link.href === url) link.textContent = 'أعد محاولة التحميل';
  }
});
