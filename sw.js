const CACHE='radar-v2';
const SHELL=['./','./index.html','./manifest.webmanifest','./icon.svg'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener('fetch',e=>{
 if(e.request.url.includes('dados.json')) return e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)));
 e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
});
