// Com internet, usa sempre a versão nova do site. Sem internet, abre a última guardada (dá para jogar sozinho).
const GUARDA = 'terrao', ARQUIVOS = ['./', 'config.js', 'motor.js', 'sala.js', 'online.js', 'elencos.json', 'continente.json', 'selecoes.json', 'gol.mp3', 'lamento.mp3'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(GUARDA).then(c => c.addAll(ARQUIVOS))); });
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || !e.request.url.startsWith(registration.scope)) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const copia = r.clone(); e.waitUntil(caches.open(GUARDA).then(c => c.put(e.request, copia))); } return r; })
    .catch(async () => await caches.match(e.request, { ignoreSearch: true }) || Response.error()));
});
