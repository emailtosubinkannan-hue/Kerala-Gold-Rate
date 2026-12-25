/* Kerala Gold Rate: service worker.
   Makes the site installable and lets it open without a connection.
   Pages and the rate files are fetched from the network first, so the rate is never older than it has to be;
   the saved copy is used only when the network fails. */
var CACHE = 'kgr-v220';
var SHELL = ['./', 'favicon.svg', 'icon-192.png', 'icon-512.png', 'manifest.webmanifest'];
var FRESH = /\/(data|global|market)\.json$/;

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(SHELL); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function keyFor(req) {
  var u = new URL(req.url);
  if (FRESH.test(u.pathname)) u.search = '';   // the page adds ?timestamp to dodge caches
  return u.href;
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  var key = keyFor(req);
  var networkFirst = req.mode === 'navigate' || FRESH.test(url.pathname) || /\.(html|css)$/.test(url.pathname);
  if (networkFirst) {
    e.respondWith(fetch(req, { cache: 'no-cache' }).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); caches.open(CACHE).then(function (c) { c.put(key, copy); }); }
      return res;
    }).catch(function () {
      return caches.match(key, { ignoreSearch: true }).then(function (hit) { return hit || caches.match('./'); });
    }));
    return;
  }
  // images and icons: show the saved copy at once and refresh it in the background
  e.respondWith(caches.match(key).then(function (hit) {
    var net = fetch(req).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); caches.open(CACHE).then(function (c) { c.put(key, copy); }); }
      return res;
    }).catch(function () { return hit; });
    return hit || net;
  }));
});

/* Morning rate notifications are handled by OneSignal (push/onesignal/OneSignalSDKWorker.js), not by this worker. */
