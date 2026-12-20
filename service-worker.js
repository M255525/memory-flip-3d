// 加入主畫面＋離線可用。network-first＋同源快取備援，不快取跨網域請求。
// github.io 所有工具共用同一個 Cache Storage：activate 只能刪「自己前綴」的舊快取，不可刪別人的。
// 上線後改版要把 CACHE_NAME 尾數 +1 再 push。
const CACHE_NAME = 'memory-flip-3d-shell-v4';
const SHELL_FILES = [
  './',
  './index.html',
  './data.js',
  './lib/three.bundle.js',
  './models.js',
  './scene.js',
  './app.js',
  './feedback.js',
  './manual.html',
  './manifest.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './thumbs/mango.webp',
  './thumbs/banana.webp',
  './thumbs/pineapple.webp',
  './thumbs/watermelon.webp',
  './thumbs/waxapple.webp',
  './thumbs/papaya.webp',
  './thumbs/grape.webp',
  './thumbs/tomato.webp',
  './thumbs/corn.webp',
  './thumbs/carrot.webp',
  './thumbs/eggplant.webp',
  './thumbs/pumpkin.webp',
  './thumbs/cooker.webp',
  './thumbs/phone.webp',
  './thumbs/radio.webp',
  './thumbs/tv.webp',
  './thumbs/bicycle.webp',
  './thumbs/top.webp',
  './thumbs/teapot.webp',
  './thumbs/thermos.webp',
  './thumbs/strawhat.webp',
  './thumbs/clock.webp',
  './thumbs/lantern.webp',
  './thumbs/sewing.webp',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(SHELL_FILES))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME && k.indexOf(CACHE_NAME.replace(/\d+$/, '')) === 0).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  if (url.origin !== location.origin) return;
  event.respondWith(
    fetch(event.request, { cache: 'reload' })
      .then((res) => {
        const copy = res.clone();
        caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
        return res;
      })
      .catch(() => caches.match(event.request, { ignoreSearch: true }))
  );
});
