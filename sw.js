const SHELL_CACHE = 'ltg-shell-v7';
const PAGES_CACHE = 'ltg-pages-v1';
const IDB_NAME = 'ltg-offline-vault';
const IDB_VERSION = 1;
const IDB_STORE = 'pages';

const SHELL_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './data/books.json',
  './data/proyectos.json'
];

let idbPromise = null;
function openVaultDB() {
  if (idbPromise) return idbPromise;
  idbPromise = new Promise((resolve, reject) => {
    const req = self.indexedDB.open(IDB_NAME, IDB_VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(IDB_STORE)) {
        db.createObjectStore(IDB_STORE, { keyPath: 'key' });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => {
      idbPromise = null;
      reject(req.error);
    };
  });
  return idbPromise;
}

function normalizeAssetKey(urlOrPath) {
  try {
    const pathname = typeof urlOrPath === 'string' && !urlOrPath.startsWith('http')
      ? urlOrPath
      : new URL(urlOrPath, self.location.href).pathname;
    const m = pathname.match(/((?:books|imprimibles|otros-recursos)\/.+)$/);
    return m ? decodeURIComponent(m[1]) : null;
  } catch (e) {
    return null;
  }
}

async function idbGetPage(key) {
  if (!key) return null;
  try {
    const db = await openVaultDB();
    return await new Promise((resolve) => {
      const tx = db.transaction(IDB_STORE, 'readonly');
      const req = tx.objectStore(IDB_STORE).get(key);
      req.onsuccess = () => resolve(req.result || null);
      req.onerror = () => resolve(null);
    });
  } catch (e) {
    return null;
  }
}

async function idbPutPage(key, blob, contentType) {
  if (!key || !blob || blob.size < 100) return false;
  try {
    const db = await openVaultDB();
    return await new Promise((resolve) => {
      const tx = db.transaction(IDB_STORE, 'readwrite');
      tx.objectStore(IDB_STORE).put({
        key,
        blob,
        contentType: contentType || blob.type || 'image/webp',
        savedAt: Date.now()
      });
      tx.oncomplete = () => resolve(true);
      tx.onerror = () => resolve(false);
    });
  } catch (e) {
    return false;
  }
}

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(SHELL_CACHE)
      .then((cache) => cache.addAll(SHELL_ASSETS))
      .then(() => self.skipWaiting())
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

  // Páginas WebP de libros, imprimibles y otros recursos: Bóveda permanente IndexedDB + respaldo CacheStorage
  const assetKey = normalizeAssetKey(url.pathname);
  if (assetKey) {
    // Si es descarga masiva controlada por la página (?ltg_dl=1 o ?ltg_dl=reload), evitar escritura duplicada en SW
    const dlMode = url.searchParams.get('ltg_dl');
    if (dlMode) {
      const cleanUrl = url.origin + url.pathname;
      const cacheMode = (dlMode === 'reload' || req.cache === 'reload') ? 'reload' : 'default';
      event.respondWith(fetch(cleanUrl, { cache: cacheMode }));
      return;
    }

    event.respondWith((async () => {
      // 1. Buscar primero en la bóveda permanente IndexedDB
      const stored = await idbGetPage(assetKey);
      if (stored && stored.blob && stored.blob.size > 100) {
        return new Response(stored.blob, {
          status: 200,
          headers: {
            'Content-Type': stored.contentType || 'image/webp',
            'X-LTG-Source': 'idb-vault'
          }
        });
      }

      // 2. Respaldo compatible con páginas guardadas anteriormente en CacheStorage
      try {
        const cache = await caches.open(PAGES_CACHE);
        const cached = await cache.match(req, { ignoreVary: true, ignoreSearch: true })
          || await cache.match(url.origin + url.pathname, { ignoreVary: true, ignoreSearch: true });
        if (cached && cached.ok) {
          // Migrar silenciosamente a IndexedDB para máxima durabilidad
          const clone = cached.clone();
          event.waitUntil(
            clone.blob().then((blob) => idbPutPage(assetKey, blob, clone.headers.get('Content-Type'))).catch(() => {})
          );
          return cached;
        }
      } catch (e) {}

      // 3. Red + guardado automático en IndexedDB
      const resp = await fetch(req);
      if (resp && resp.ok) {
        const clone = resp.clone();
        const ct = clone.headers.get('Content-Type') || 'image/webp';
        event.waitUntil(
          clone.blob().then((blob) => idbPutPage(assetKey, blob, ct)).catch(() => {})
        );
      }
      return resp;
    })());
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
      .catch(async () => {
        const hit = await caches.match(req, { ignoreVary: true, ignoreSearch: true });
        if (hit) return hit;
        if (req.mode === 'navigate') {
          return (await caches.match('./index.html')) || (await caches.match('./'));
        }
        return Response.error();
      })
  );
});
