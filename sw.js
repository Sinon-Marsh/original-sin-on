// Original Sin-on — service worker: works offline after the first visit.
const VERSION = 'sin-on-v68';
const SHELL = ['./', 'index.html', 'manifest.webmanifest',   "assets/fonts/cormorant-garamond-latin-400-italic.woff2",  "assets/fonts/cormorant-garamond-latin-400-normal.woff2",  "assets/fonts/cormorant-garamond-latin-500-italic.woff2",  "assets/fonts/cormorant-garamond-latin-500-normal.woff2",  "assets/fonts/cormorant-garamond-latin-600-normal.woff2",  "assets/fonts/inter-latin-400-normal.woff2",  "assets/fonts/inter-latin-500-normal.woff2",  "assets/fonts/inter-latin-600-normal.woff2",  "assets/gan.js", "assets/qrcode.js",  "assets/grip-d.png",  "assets/grip-none.png",  "assets/grip-u.png",  "assets/sinon-180.png",  "assets/sinon-192.png",  "assets/sinon-32.png",  "assets/sinon-512.png",  "assets/sinon-maskable-512.png",  "assets/logo.png",  "data/obl.json",  "data/pbl.json",  "data/pbl2.json",  "data/cs.json"];
self.addEventListener('install', e => {
  // cache: 'reload' skips the browser's HTTP cache so a new version never precaches old files.
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL.map(u => new Request(u, {cache: 'reload'})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return; // GitHub API goes to the network
  const isPage = req.mode === 'navigate' || /\/(index\.html)?$|manifest\.webmanifest$/.test(new URL(req.url).pathname);
  const path = new URL(req.url).pathname;
  if (req.mode === 'navigate' && !/\/$|\.[a-z]+$/i.test(path)) return; // e.g. /original-sin-on without the slash: let GitHub redirect
  if (isPage) {
    // Stale-while-revalidate: open instantly from cache, refresh in the background.
    e.respondWith(caches.open(VERSION).then(async c => {
      const cached = await c.match(req, {ignoreSearch: true}) || await c.match('index.html');
      const net = fetch(req, {cache: 'no-store'}).then(r => { if (r.ok) c.put(req, r.clone()); return r; }).catch(() => cached);
      return cached || net;
    }));
  } else {
    e.respondWith(caches.match(req, {ignoreSearch: true}).then(r => r || fetch(req).then(res => {
      if (res.ok) caches.open(VERSION).then(c => c.put(req, res.clone()));
      return res;
    })));
  }
});
