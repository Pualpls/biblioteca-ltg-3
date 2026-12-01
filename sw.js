const SHELL_CACHE = 'ltg-shell-v6';
const PAGES_CACHE = 'ltg-pages-v1';

const SHELL_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './data/books.json',
  './data/proyectos.json'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(SHELL_CACHE).then((cache) => cache.addAll(SHELL_ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((k) => k !== SHELL_CACHE && k !== PAGES_CACHE)
          .map((k) => caches.delete(k))
      )
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Páginas WebP de libros, imprimibles y otros recursos: Cache-First permanente (velocidad instantánea)
  if (url.pathname.includes('/books/') || url.pathname.includes('/imprimibles/') || url.pathname.includes('/otros-recursos/')) {
    event.respondWith(
      caches.open(PAGES_CACHE).then(async (cache) => {
        const cached = await cache.match(req);
        if (cached) return cached;
        const resp = await fetch(req);
        if (resp && resp.ok) {
          cache.put(req, resp.clone());
        }
        return resp;
      })
    );
    return;
  }

  // Catálogos JSON y shell HTML: Network-First con respaldo offline
  event.respondWith(
    fetch(req)
      .then((resp) => {
        if (resp && resp.ok) {
          const clone = resp.clone();
          caches.open(SHELL_CACHE).then((cache) => cache.put(req, clone));
        }
        return resp;
      })
      .catch(() => caches.match(req))
  );
});
