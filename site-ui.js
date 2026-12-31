/* Kerala Gold Rate: notification bell and Install app button for every inner page.
   Same behaviour as the home page: the bell asks for permission and OneSignal keeps the subscription (tagged with the
   page language), the Install button uses the browser's own install prompt. Nothing here loads until the visitor
   first touches the page, so it adds nothing to the first paint. */
(function () {
  var ml = /^ml/i.test(document.documentElement.lang || '');
  var T = {
    on: ['You will get the new Kerala gold rate every morning around 10 am.', 'എല്ലാ ദിവസവും രാവിലെ ഏകദേശം 10 മണിക്ക് പുതിയ കേരള സ്വർണവില നിങ്ങൾക്ക് ലഭിക്കും.'],
    off: ['Rate notifications are off.', 'വില അറിയിപ്പുകൾ ഓഫാക്കി.'],
    denied: ['Allow notifications for this site in your browser settings, then tap the bell again.', 'ബ്രൗസർ ക്രമീകരണത്തിൽ ഈ സൈറ്റിന് അറിയിപ്പുകൾ അനുവദിക്കുക, എന്നിട്ട് വീണ്ടും മണി അമർത്തുക.'],
    nosup: ['This browser does not support notifications.', 'ഈ ബ്രൗസർ അറിയിപ്പുകൾ പിന്തുണയ്ക്കുന്നില്ല.'],
    fail: ['Could not turn on notifications. Please try again in a minute.', 'അറിയിപ്പുകൾ ഓണാക്കാനായില്ല. ഒരു മിനിറ്റ് കഴിഞ്ഞ് വീണ്ടും ശ്രമിക്കുക.'],
    sdk: ['The notification service could not load. Turn off your ad blocker for this site and try again.', 'അറിയിപ്പ് സേവനം ലോഡ് ചെയ്യാനായില്ല. ആഡ് ബ്ലോക്കർ ഓഫാക്കി വീണ്ടും ശ്രമിക്കുക.'],
    ios: ['On iPhone: tap the Share button, then Add to Home Screen.', 'iPhone-ൽ: Share ബട്ടൺ അമർത്തി Add to Home Screen തിരഞ്ഞെടുക്കുക.'],
    menu: ['To install: open your browser menu, then tap Install app or Add to Home screen.', 'ഇൻസ്റ്റാൾ ചെയ്യാൻ: ബ്രൗസർ മെനു തുറന്ന് Install app അല്ലെങ്കിൽ Add to Home screen തിരഞ്ഞെടുക്കുക.'],
    done: ['App installed', 'ആപ്പ് ഇൻസ്റ്റാൾ ചെയ്തു'],
    turnon: ['Turn on rate notifications', 'വില അറിയിപ്പുകൾ ഓണാക്കുക'],
    turnoff: ['Rate notifications are on. Tap to turn off', 'വില അറിയിപ്പുകൾ ഓണാണ്. ഓഫാക്കാൻ അമർത്തുക']
  };
  function t(k) { return T[k][ml ? 1 : 0]; }
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} return null; }

  var toast = null, tt = 0;
  function say(msg) {
    if (!toast) { toast = document.createElement('div'); toast.className = 'ktoast'; toast.setAttribute('role', 'status'); document.body.appendChild(toast); }
    toast.textContent = msg; toast.hidden = false; clearTimeout(tt); tt = setTimeout(function () { toast.hidden = true; }, 7000);
  }

  /* ---- install ---- */
  var inst = document.getElementById('kinst'), dp = null;
  var standalone = (window.matchMedia && (matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: minimal-ui)').matches || matchMedia('(display-mode: fullscreen)').matches)) || navigator.standalone === true || /^android-app:/.test(document.referrer || '');
  var ios = /iphone|ipad|ipod/i.test(navigator.userAgent) && !window.MSStream;
  if (inst) {
    if (standalone) { inst.textContent = '\u2713 ' + t('done'); inst.disabled = true; inst.className += ' done'; }
    window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); dp = e; });
    window.addEventListener('appinstalled', function () { inst.textContent = '\u2713 ' + t('done'); inst.disabled = true; inst.className += ' done'; });
    inst.addEventListener('click', function () {
      if (dp) { var p = dp; dp = null; p.prompt(); if (p.userChoice) p.userChoice.catch(function () {}); return; }
      say(t(ios ? 'ios' : 'menu'));
    });
  }
  if ('serviceWorker' in navigator) window.addEventListener('load', function () { navigator.serviceWorker.register('/sw.js').catch(function () {}); });

  /* ---- bell ---- */
  var bell = document.getElementById('kbell');
  if (!bell) return;
  var KEY = 'kgr_nt', APP = null, OS = null, sdk = null;
  var env = 'Notification' in window && 'serviceWorker' in navigator && 'PushManager' in window;
  function isOn() {
    if (!env || Notification.permission !== 'granted') return false;
    if (OS) { try { return OS.User.PushSubscription.optedIn === true && !!OS.User.PushSubscription.id; } catch (e) {} }
    return ls(KEY) === '1';
  }
  function paint() {
    var on = isOn();
    bell.className = 'kbell' + (on ? '' : ' off');
    var l = t(on ? 'turnoff' : 'turnon'); bell.setAttribute('aria-label', l); bell.title = l;
  }
  function tag() { try { if (OS) OS.User.addTag('lang', ml ? 'ml' : 'en'); } catch (e) {} }
  function appId() {
    if (APP) return Promise.resolve(APP);
    return fetch('/onesignal.json?' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { if (!j || !j.appId) throw new Error('no-app'); APP = j.appId; return APP; });
  }
  function load() {
    if (sdk) return sdk;
    sdk = appId().then(function (id) {
      return new Promise(function (res, rej) {
        window.OneSignalDeferred = window.OneSignalDeferred || [];
        window.OneSignalDeferred.push(function (O) {
          O.init({ appId: id, serviceWorkerOverrideForTypical: true, serviceWorkerPath: 'push/onesignal/OneSignalSDKWorker.js',
                   serviceWorkerParam: { scope: '/push/onesignal/' }, notifyButton: { enable: false }, autoResubscribe: true })
            .then(function () { OS = O; try { O.User.PushSubscription.addEventListener('change', paint); } catch (e) {} if (isOn()) tag(); paint(); res(O); },
              function (e) { var m = String((e && (e.message || e)) || ''); if (/already initiali/i.test(m)) { OS = O; paint(); res(O); return; } rej(e); });
        });
        var s = document.createElement('script'); s.src = 'https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js'; s.defer = true;
        s.onerror = function () { rej(new Error('sdk-blocked')); }; document.head.appendChild(s);
      });
    });
    sdk.catch(function () { sdk = null; });
    return sdk;
  }
  function enable() {
    if (Notification.permission === 'denied') { say(t('denied')); return; }
    load().then(function (O) {
      return O.Notifications.requestPermission().then(function () {
        if (!O.Notifications.permission) { paint(); return; }
        return Promise.resolve(O.User.PushSubscription.optIn()).then(function () {
          var n = 0; (function chk() {
            var id = null; try { id = O.User.PushSubscription.id; } catch (e) {}
            if (id) { ls(KEY, '1'); tag(); paint(); say(t('on')); }
            else if (n++ < 14) setTimeout(chk, 500);
            else { ls(KEY, null); paint(); say(t('fail')); }
          })();
        });
      });
    }).catch(function (e) { paint(); say(String(e && e.message) === 'sdk-blocked' ? t('sdk') : t('fail')); });
  }
  function disable() {
    ls(KEY, null);
    load().then(function (O) { try { O.User.PushSubscription.optOut(); } catch (e) {} paint(); say(t('off')); }).catch(function () { paint(); say(t('off')); });
  }
  paint();
  bell.addEventListener('click', function () {
    if (!env) { say(t('nosup')); return; }
    if (isOn()) disable(); else enable();
  });
  if (env && Notification.permission !== 'denied') {
    var warm = function () {
      ['pointerdown', 'scroll', 'keydown'].forEach(function (ev) { window.removeEventListener(ev, warm); });
      setTimeout(function () { load().catch(function () {}); }, 400);
    };
    ['pointerdown', 'scroll', 'keydown'].forEach(function (ev) { window.addEventListener(ev, warm, { passive: true, once: true }); });
  }
})();

/* ---- phone bottom bar (the home pages carry their own copy) ---- */
(function () {
  if (document.getElementById('bnav')) return;
  var ml = /^ml/i.test(document.documentElement.lang || ''), home = ml ? '/ml/' : '/';
  var p = location.pathname.replace(/^.*\//, '');
  var on = location.pathname.indexOf('/blog/') >= 0 ? 4 : /news/.test(p) ? 3 : /calculator|price-calculation/.test(p) ? 2 : /history|yesterday|gold-rate-kerala-[a-z]+-\d{4}/.test(p) ? 1 : -1;
  var IC = ['<i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/></svg></i>', '<i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7L4 8.6M4 4v4.6h4.6M12 8v4.5l3 2"/></svg></i>', '<i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3h14v18H5zM8 7h8M8 12h1.5M14.500 12H16M8 16.5h1.5M14.500 16.5H16"/></svg></i>', '<i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v16H4zM8 8h8M8 12h8M8 16h5"/></svg></i>', '<i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6.5C10 5 7 4.5 4 5v13c3-.5 6 0 8 1.5 2-1.500 5-2 8-1.500V5c-3-.5-6 0-8 1.500zM12 6.500v13"/></svg></i>'];
  var items = [[home, 'Home', 'ഹോം'], [home + '#s-day', 'History', 'ചരിത്രം'], [home + '#s-calc', 'Calculator', 'കണക്ക്'],
    ['/gold-rate-news-kerala.html', 'News', 'വാർത്ത'], ['/blog/', 'Blog', 'ബ്ലോഗ്']];
  var css = document.createElement('style');
  css.textContent = '#bnav{display:none}@media (max-width:759px){body{padding-bottom:calc(72px + env(safe-area-inset-bottom,0px))}' +
    '#bnav{display:flex;position:fixed;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom,0px));z-index:15;background:var(--card);border:1px solid var(--line);border-radius:22px;padding:6px 2px;box-shadow:0 6px 24px rgba(0,0,0,.18)}' +
    '#bnav a{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;gap:2px;text-decoration:none;color:var(--muted);font-size:11px;line-height:1.5;font-weight:600;white-space:nowrap}' +
    '#bnav i{display:block;padding:3px 14px;border-radius:999px}#bnav svg{display:block;width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}' +
    '#bnav a.on{color:var(--text)}#bnav a.on i{background:#7a1f2b;color:#fff}.ktoast{margin-bottom:76px}}@media print{#bnav{display:none}}';
  document.head.appendChild(css);
  var n = document.createElement('nav'); n.id = 'bnav'; n.setAttribute('aria-label', 'Quick menu');
  items.forEach(function (it, k) {
    var a = document.createElement('a'); a.href = it[0]; if (k === on) a.className = 'on';
    a.innerHTML = IC[k] + '<span>' + it[ml ? 2 : 1] + '</span>';
    // History and Calculator are gold sections, hidden while the home page is in silver mode
    if (k === 1 || k === 2) a.addEventListener('click', function () { try { localStorage.setItem('kgr_metal', 'gold'); } catch (e) {} });
    n.appendChild(a);
  });
  document.body.appendChild(n);
})();

/* 1 January 2027 only: New Year greeting */
(function(){var d=new Date();if(d.getFullYear()===2027&&d.getMonth()===0&&d.getDate()===1&&document.head){var s=document.createElement('script');s.src='/newyear.js?v=3';document.head.appendChild(s)}})();
