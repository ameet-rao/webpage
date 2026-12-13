/* Daily Dump service worker: instant offline open + Android share target. */
const VERSION = 'dd-v4';
const SHELL = ['./', './index.html', './manifest.json', './icons/icon.svg', './icons/icon-192.png', './icons/icon-512.png', './icons/apple-touch-icon.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION && k.startsWith('dd-v')).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);

  // Android share sheet → stash the payload, then open the app.
  if (e.request.method === 'POST' && url.pathname.endsWith('/share-target')) {
    e.respondWith((async () => {
      const form = await e.request.formData();
      const cache = await caches.open('dd-share');
      const files = form.getAll('images').filter((f) => f && f.size);
      await Promise.all(files.map((f, i) => cache.put('file-' + i, new Response(f, { headers: { 'content-type': f.type || 'image/jpeg' } }))));
      await cache.put('meta', new Response(JSON.stringify({
        title: form.get('title') || '', text: form.get('text') || '', url: form.get('url') || '', files: files.length,
      })));
      return Response.redirect('./?share=1', 303);
    })());
    return;
  }

  if (e.request.method !== 'GET') return;

  // Finish the Lyric lives in its own folder and is not part of the Daily Dump shell.
  if (url.pathname.includes('/finish-the-lyric/')) return;
  if (url.pathname.includes('/abyss/')) return;

  // Google Fonts: stale-while-revalidate.
  if (/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) {
    e.respondWith(swr(e, 'dd-fonts'));
    return;
  }

  // App shell (same origin): stale-while-revalidate so it opens instantly.
  if (url.origin === self.location.origin) {
    e.respondWith(swr(e, VERSION, e.request.mode === 'navigate' ? './index.html' : null));
  }
  // Everything else (Apps Script) goes straight to the network.
});

async function swr(e, name, fallback) {
  const cache = await caches.open(name);
  const key = e.request.mode === 'navigate' ? new Request(new URL('./index.html', self.location).href) : e.request;
  const hit = await cache.match(key, { ignoreSearch: e.request.mode === 'navigate' });
  const net = fetch(e.request).then((res) => {
    if (res && res.ok && (res.type === 'basic' || res.type === 'cors')) cache.put(key, res.clone());
    return res;
  }).catch(() => null);
  if (hit) { e.waitUntil(net); return hit; }
  const res = await net;
  if (res) return res;
  if (fallback) { const f = await cache.match(fallback); if (f) return f; }
  return new Response('Offline', { status: 503 });
}
