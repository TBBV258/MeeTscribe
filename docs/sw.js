// Liga o isolamento da página (COOP/COEP), que o GitHub Pages não permite configurar.
// Com ele o Whisper usa vários núcleos do processador. Também deixa a app abrir sem Internet.
const CACHE = 'mt-app-2';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(Promise.all([self.clients.claim(), caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('mt-app-') && n !== CACHE).map(n => caches.delete(n))))])));
const isolar = r => { if (!r || r.status === 0 || r.type === 'opaque') return r; const h = new Headers(r.headers);
  h.set('Cross-Origin-Opener-Policy', 'same-origin'); h.set('Cross-Origin-Embedder-Policy', 'require-corp'); h.set('Cross-Origin-Resource-Policy', 'cross-origin');
  return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h }); };
self.addEventListener('fetch', e => { const q = e.request, u = new URL(q.url);
  if (q.method !== 'GET' || (q.cache === 'only-if-cached' && q.mode !== 'same-origin')) return;
  const nosso = u.origin === location.origin, lib = u.host === 'cdn.jsdelivr.net';
  if (!nosso && !lib) return;               // os modelos do Hugging Face já ficam em cache pela própria biblioteca
  e.respondWith((async () => { const c = await caches.open(CACHE), fixo = lib || u.pathname.includes('/vendor/');
    if (fixo) { const g = await c.match(q.url); if (g) return isolar(g); }
    try { const r = await fetch(q); if (r.ok) { const k = r.clone(); e.waitUntil(c.put(q.url, k).catch(() => {})); } return isolar(r); }
    catch (x) { const g = await c.match(q.url); if (g) return isolar(g); throw x; } })()); });
