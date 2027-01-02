// Rassegna: rete prima di tutto, copia di riserva per aprire l'app anche senza linea.
const C='rassegna-v1';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','index.html','manifest.webmanifest','icon-180.png'])))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||/\.(mp4|mp3)$/.test(u.pathname))return;
 e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=u.pathname.endsWith('edizioni.json')?'data/edizioni.json':e.request;const cp=r.clone();caches.open(C).then(c=>c.put(k,cp))}return r}).catch(()=>caches.match(u.pathname.endsWith('edizioni.json')?'data/edizioni.json':e.request)))});
