/* Brandeeze admin app: lets the panel install on phones and open instantly.
   Only the app shell (HTML, CSS, JS, icons) is cached. Data always comes live from Supabase and is never cached. */
const C = 'bz-admin-v1';
const SHELL = ['/admin/', '/admin/admin.css', '/admin/admin.js', '/admin/ui.js', '/admin/manifest.webmanifest', '/admin/icons/icon-192.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(SHELL)).catch(() => {})); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || !u.pathname.startsWith('/admin')) return; // Supabase etc. go straight to the network
  e.respondWith(fetch(e.request).then(r => { const copy = r.clone(); caches.open(C).then(c => c.put(e.request, copy)).catch(() => {}); return r; })
    .catch(() => caches.match(e.request).then(m => m || caches.match('/admin/'))));
});
