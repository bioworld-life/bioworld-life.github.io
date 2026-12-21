const CACHE='bioworld-app-v1';
const SHELL=['/app/','/app/index.html','/app/manifest.webmanifest','/app/icon-192.png','/app/icon-512.png','/data/articles.json','/data/library.json','/data/player.json'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);
 if(e.request.method!=='GET')return;
 // Never cache audio/video streams
 if(/\.(mp3|mp4|m4a|ogg|webm)$/i.test(u.pathname))return;
 if(u.origin===location.origin&&(u.pathname.startsWith('/app/')||u.pathname.startsWith('/data/'))){
  e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('/app/'))));
 }
});
