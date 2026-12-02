/* Offline support: keeps a copy of the app on the phone. Bump VERSION when files change. */
const VERSION="tingkat-v285";
const SHELL=["./","index.html","manifest.webmanifest","icon-192.png","icon-512.png","i18n/ms.json","i18n/zh-Hans.json","i18n/zh-Hant.json","i18n/ko.json","i18n/ja.json"];
/* files that never change (fonts, animation library) live in a store that updates keep, so an update does not download them again.
   If one of these files ever changes, give it a new file name or bump STATIC. */
const STATIC="macaron-static-1",KEEP=["lib/gsap.min.js","fonts/plus-jakarta-sans-vietnamese-400-normal.woff2","fonts/plus-jakarta-sans-latin-ext-400-normal.woff2","fonts/plus-jakarta-sans-latin-400-normal.woff2","fonts/plus-jakarta-sans-vietnamese-500-normal.woff2","fonts/plus-jakarta-sans-latin-ext-500-normal.woff2","fonts/plus-jakarta-sans-latin-500-normal.woff2","fonts/plus-jakarta-sans-vietnamese-600-normal.woff2","fonts/plus-jakarta-sans-latin-ext-600-normal.woff2","fonts/plus-jakarta-sans-latin-600-normal.woff2","fonts/plus-jakarta-sans-vietnamese-700-normal.woff2","fonts/plus-jakarta-sans-latin-ext-700-normal.woff2","fonts/plus-jakarta-sans-latin-700-normal.woff2","fonts/playfair-display-vietnamese-600-normal.woff2","fonts/playfair-display-latin-ext-600-normal.woff2","fonts/playfair-display-latin-600-normal.woff2","fonts/playfair-display-vietnamese-700-normal.woff2","fonts/playfair-display-latin-ext-700-normal.woff2","fonts/playfair-display-latin-700-normal.woff2"];
self.addEventListener("install",e=>{e.waitUntil(Promise.all([caches.open(VERSION).then(c=>c.addAll(SHELL)),caches.open(STATIC).then(c=>Promise.all(KEEP.map(f=>c.match(f).then(m=>m||c.add(f)))))]).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION&&k!==STATIC).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!=="GET")return;
  const page=r.mode==="navigate"||r.url.endsWith("index.html")||r.url.endsWith("labels.json")||r.url.includes("/i18n/");
  if(page){const net=fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(VERSION).then(c=>c.put(r,cp))}return res});
    /* use the network copy when it answers quickly; on a slow connection show the saved copy after 3 s (the new copy is still saved for next time) */
    e.waitUntil(net.catch(()=>{}));
    e.respondWith(new Promise(done=>{let over=false;const fin=x=>{if(!over){over=true;done(x)}},saved=()=>caches.match(r).then(m=>m||caches.match("index.html"));
      const t=setTimeout(()=>saved().then(m=>{if(m)fin(m)}),3000);
      net.then(res=>{clearTimeout(t);fin(res)}).catch(()=>{clearTimeout(t);saved().then(m=>fin(m||Response.error()))})}));return}
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok||res.type==="opaque"){const cp=res.clone();caches.open(/\/(fonts|lib)\//.test(r.url)?STATIC:VERSION).then(c=>c.put(r,cp))}return res})))});
