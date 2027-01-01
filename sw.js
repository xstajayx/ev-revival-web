// Retirement worker: remove only this site's legacy caches. Never cache or
// intercept the protected ESP32 installer, firmware or compliance downloads.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(key => /^ev-revival-v\d+$/.test(key)).map(key => caches.delete(key)));
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || event.request.mode !== 'navigate' ||
      url.origin !== self.location.origin || url.pathname.endsWith('/ev-revival-local.html') ||
      url.pathname.includes('/ev-revival-local/')) return;
  event.respondWith(fetch(event.request).catch(() => new Response(
    '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>EV Revival Cloud has closed</title><main><h1>EV Revival Cloud has closed</h1><p>Reconnect to open the separate <a href="/ev-revival-local.html">EV Revival Local ESP32 project and installer</a>.</p><p><a href="https://jworldcreations.com/">JWorld Creations</a></p></main></html>',
    {status:200,headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'}}
  )));
});
