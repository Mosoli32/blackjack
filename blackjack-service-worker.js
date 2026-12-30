self.addEventListener('install',e=>e.waitUntil(caches.open('blackjack-v3').then(c=>c.addAll(['./','./index.html','./blackjack-manifest.json']))));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request))));
