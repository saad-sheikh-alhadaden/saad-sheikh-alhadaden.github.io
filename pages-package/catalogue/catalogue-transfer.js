// Observe only explicitly initiated catalogue downloads. Pages, images and normal
// navigation continue to use the browser's network and cache behavior.
self.addEventListener('install', event => event.waitUntil(self.skipWaiting()));
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));

self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  const id = url.searchParams.get('transfer');
  if (event.request.method !== 'GET' || !id || url.origin !== self.location.origin ||
      !url.pathname.startsWith('/catalogue/downloads/')) return;

  async function notify(phase) {
    const windows = await self.clients.matchAll({ type: 'window' });
    for (const client of windows) client.postMessage({ id, phase });
  }

  url.searchParams.delete('transfer');
  event.respondWith((async () => {
    try {
      await notify('receiving');
      const response = await fetch(url, { headers: event.request.headers, signal: event.request.signal });
      if (!response.ok || !response.body) {
        await notify('failed');
        return response;
      }
      const reader = response.body.getReader();
      const stream = new ReadableStream({
        async pull(controller) {
          try {
            const { value, done } = await reader.read();
            if (done) {
              await notify('finished');
              controller.close();
            } else {
              controller.enqueue(value);
            }
          } catch (error) {
            await notify('failed');
            controller.error(error);
          }
        },
        async cancel(reason) {
          try { await reader.cancel(reason); } finally { await notify('finished'); }
        }
      });
      const headers = new Headers(response.headers);
      if (headers.has('content-encoding')) {
        headers.delete('content-encoding');
        headers.delete('content-length');
      }
      return new Response(stream, { status: response.status, statusText: response.statusText, headers });
    } catch (error) {
      await notify('failed');
      throw error;
    }
  })());
});
