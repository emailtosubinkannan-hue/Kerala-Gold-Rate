/* Kerala Gold Rate: service worker.
   Makes the site installable and lets it open without a connection.
   Pages and the rate files are fetched from the network first, so the rate is never older than it has to be;
   the saved copy is used only when the network fails. */
var CACHE = 'kgr-v12';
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
  var networkFirst = req.mode === 'navigate' || FRESH.test(url.pathname) || /\.(html)$/.test(url.pathname);
  if (networkFirst) {
    e.respondWith(fetch(req).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); caches.open(CACHE).then(function (c) { c.put(key, copy); }); }
      return res;
    }).catch(function () {
      return caches.match(key).then(function (hit) { return hit || caches.match('./'); });
    }));
    return;
  }
  // images, styles, icons: show the saved copy at once and refresh it in the background
  e.respondWith(caches.match(key).then(function (hit) {
    var net = fetch(req).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); caches.open(CACHE).then(function (c) { c.put(key, copy); }); }
      return res;
    }).catch(function () { return hit; });
    return hit || net;
  }));
});

/* ===== rate notifications =====
   The page tells this worker which rate the visitor has already seen ("seen"). When the browser wakes the worker
   (periodic background sync, or the page asking) it reads data.json and shows one notification for a new day's
   rate. Nothing is sent to any server, and nothing is shown for a rate the visitor has already seen. */
var NT = 'kgr-notify', NK = 'state';

function readState() {
  return caches.open(NT).then(function (c) { return c.match(NK); }).then(function (r) { return r ? r.json() : {}; }).catch(function () { return {}; });
}
function writeState(st) {
  return caches.open(NT).then(function (c) { return c.put(NK, new Response(JSON.stringify(st))); }).catch(function () {});
}
function lastSlot(o) { return o ? (o.e || o.a || o.m || 0) : 0; }
function rateOf(d) {
  var t = (d && d.today) || {}, sl = (d && d.slots) || {};
  var dates = Object.keys(sl).sort(), prev = 0;
  for (var i = dates.length - 1; i >= 0; i--) { if (dates[i] < t.date) { prev = lastSlot(sl[dates[i]]); break; } }
  return { date: t.date, rate: lastSlot(t) || lastSlot(sl[t.date]), prev: prev };
}
function inr(n) { return '₹' + Number(n).toLocaleString('en-IN'); }

function checkRate() {
  return Promise.all([readState(), fetch('data.json?t=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.json(); })]).then(function (a) {
    var st = a[0], r = rateOf(a[1]);
    if (!r.rate) return;
    var key = r.date + ':' + r.rate;
    if (st.key === key) return;
    var first = !st.key;                      // nothing seen yet: remember it, do not notify
    st.key = key;
    return writeState(st).then(function () {
      if (first) return;
      var ml = st.lang === 'ml', diff = r.prev ? r.rate - r.prev : 0, line;
      if (ml) line = '22K · പവന് ' + inr(r.rate * 8) + ' · ' + (!r.prev ? '' : diff > 0 ? 'ഇന്നലത്തേക്കാൾ ' + inr(diff) + ' കൂടി' : diff < 0 ? 'ഇന്നലത്തേക്കാൾ ' + inr(-diff) + ' കുറഞ്ഞു' : 'ഇന്നലെ മുതൽ മാറ്റമില്ല');
      else line = '22K · ' + inr(r.rate * 8) + ' per pavan' + (!r.prev ? '' : diff > 0 ? ' · up ' + inr(diff) + ' since yesterday' : diff < 0 ? ' · down ' + inr(-diff) + ' since yesterday' : ' · no change since yesterday');
      var title = ml ? 'ഇന്നത്തെ സ്വർണവില: ' + inr(r.rate) + '/ഗ്രാം' : 'Kerala gold rate today: ' + inr(r.rate) + '/g';
      return self.registration.showNotification(title, { body: line.replace(/ · $/, ''), icon: 'icon-192.png', badge: 'icon-192.png', tag: 'kgr-rate', renotify: true, data: { url: './' } });
    });
  }).catch(function () {});
}

self.addEventListener('periodicsync', function (e) { if (e.tag === 'kgr-rate') e.waitUntil(checkRate()); });

self.addEventListener('message', function (e) {
  var m = e.data || {};
  if (m.type !== 'seen') return;
  e.waitUntil(readState().then(function (st) {
    st.lang = m.lang === 'ml' ? 'ml' : 'en';
    return fetch('data.json?t=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (d) {
      var r = rateOf(d); if (r.rate) st.key = r.date + ':' + r.rate;
    }).catch(function () {}).then(function () { return writeState(st); });
  }));
});

self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
    for (var i = 0; i < list.length; i++) { if ('focus' in list[i]) return list[i].focus(); }
    return self.clients.openWindow('./');
  }));
});
