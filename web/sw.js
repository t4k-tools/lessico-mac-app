// VERSION e FILES sono inseriti durante la generazione della versione web.
const prefix = 'lessico-offline-';
const cacheName = prefix + VERSION;
self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(cacheName);
    // addAll è atomico. Se manca un file, resta attiva la versione precedente.
    await cache.addAll(FILES.map(path => new Request(path,{
      cache:path===BUNDLE ? 'force-cache' : 'reload',
      integrity:path==='/' ? INDEX_SRI : (path===BUNDLE ? BUNDLE_SRI : ''),
      redirect:'error'
    })));
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) {
      if (key.startsWith(prefix) && key!==cacheName) await caches.delete(key);
    }
    await self.clients.claim();
  })());
});
self.addEventListener('message', event => {
  if (event.data!=='lessico-status' || !event.ports[0]) return;
  event.waitUntil((async () => {
    const cache = await caches.open(cacheName);
    const keys = new Set((await cache.keys()).map(request=>new URL(request.url).pathname));
    event.ports[0].postMessage({version:VERSION,ready:FILES.every(path=>keys.has(path))});
  })());
});
self.addEventListener('fetch', event => {
  const req=event.request, url=new URL(req.url);
  if (req.method!=='GET' || url.origin!==self.location.origin || req.headers.has('range')) return;
  const path = url.pathname==='/index.html' ? '/' : url.pathname;
  if (!FILES.includes(path)) return;
  event.respondWith((async () => {
    const cache = await caches.open(cacheName);
    const hit = await cache.match(path);
    if (hit) return hit;
    const response = await fetch(req);
    if (response.ok && !response.redirected && path!=='/') {
      try { await cache.put(path,response.clone()); } catch {}
    }
    return response;
  })());
});
