// 擬真水族箱：沒有網路也打得開（共用套件 ../kit/ 也一起存）。有網路一定拿最新的，沒網路才用上次存的。
const C = 'aquarium-v1', BASE = new URL('./', self.location.href).pathname, KIT = new URL('../kit/', self.location.href).pathname;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== self.location.origin || !(u.pathname.startsWith(BASE) || u.pathname.startsWith(KIT)) || u.pathname.endsWith('version.txt')) return;
  e.respondWith(fetch(e.request, { cache: 'no-cache' }).then(r => { if (r.ok) { const c = r.clone(); caches.open(C).then(x => x.put(u.pathname, c)); } return r; })
    .catch(() => caches.match(u.pathname).then(r => r || Response.error())));
});
