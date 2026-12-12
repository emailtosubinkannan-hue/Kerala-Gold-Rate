/* Gulf page: pick countries, get that country's gold rate as a push at about 10 am local time, install the app.
   Uses the same OneSignal app as the home page. Devices are tagged gulf_AE ... gulf_BH = 1 and glang = en or ml.
   A visitor who is not already getting the Kerala morning push is tagged lang = gulf, so only the Gulf message reaches them. */
(function () {
  var card = document.getElementById("gp");
  if (!card) return;
  var ML = card.getAttribute("data-lang") === "ml", CODES = ["AE", "SA", "QA", "KW", "OM", "BH"];
  var S = ML ? {
    pick: "ഒരു രാജ്യമെങ്കിലും തിരഞ്ഞെടുക്കുക.", on: "ഓണാണ്. ഓരോ ദിവസവും രാവിലെ 10 മണിക്ക് (ആ രാജ്യത്തെ സമയം) വില ലഭിക്കും.", saved: "രാജ്യങ്ങൾ പുതുക്കി.",
    blocked: "ബ്രൗസർ ക്രമീകരണത്തിൽ ഈ സൈറ്റിന് നോട്ടിഫിക്കേഷൻ അനുവദിക്കുക, എന്നിട്ട് വീണ്ടും ശ്രമിക്കുക.", fail: "ഇപ്പോൾ ഓണാക്കാനായില്ല. കുറച്ച് കഴിഞ്ഞ് വീണ്ടും ശ്രമിക്കുക.",
    unsup: "ഈ ബ്രൗസറിൽ നോട്ടിഫിക്കേഷൻ ലഭ്യമല്ല. Chrome ഉപയോഗിക്കുക; iPhone-ൽ ആദ്യം ആപ്പ് ഹോം സ്ക്രീനിൽ ചേർക്കുക.",
    turnon: "നോട്ടിഫിക്കേഷൻ ഓണാക്കുക", update: "രാജ്യങ്ങൾ സേവ് ചെയ്യുക", off: "ഓഫാക്കുക", ios: "iPhone-ൽ: Share ബട്ടൺ അമർത്തി Add to Home Screen തിരഞ്ഞെടുക്കുക.",
    desk: "ബ്രൗസർ മെനുവിൽ നിന്ന് Install app / Add to Home screen തിരഞ്ഞെടുക്കുക.", installed: "ആപ്പ് ഇൻസ്റ്റാൾ ചെയ്തിട്ടുണ്ട്."
  } : {
    pick: "Pick at least one country.", on: "On. You will get the rate every morning at 10 am (local time in the country you picked).", saved: "Countries updated.",
    blocked: "Allow notifications for this site in your browser settings, then try again.", fail: "Could not turn notifications on. Please try again in a minute.",
    unsup: "This browser cannot show notifications. Use Chrome, or on iPhone add the app to your home screen first.",
    turnon: "Turn on notifications", update: "Save countries", off: "Turn off", ios: "On iPhone: tap the Share button, then Add to Home Screen.",
    desk: "Use your browser menu: Install app or Add to Home screen.", installed: "The app is installed."
  };
  var $ = function (s) { return card.querySelector(s); };
  var boxes = [].slice.call(card.querySelectorAll('input[type=checkbox]')), go = $(".gp-go"), off = $(".gp-off"), msg = $(".gp-msg"), inst = $(".gp-inst"), hint = $(".gp-ih");
  var KEY = "kgr_gulf", APP = null, OS = null, sdk = null, env = "Notification" in window && "serviceWorker" in navigator && "PushManager" in window;
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} return null; }
  function say(t, bad) { msg.textContent = t; msg.className = "gp-msg" + (bad ? " bad" : ""); }
  function sel() { return boxes.filter(function (b) { return b.checked; }).map(function (b) { return b.value; }); }
  function saved() { var a = (ls(KEY) || "").split(",").filter(function (c) { return CODES.indexOf(c) > -1; }); return a; }
  function active() { return env && Notification.permission === "granted" && saved().length > 0; }
  function paint() {
    var a = active();
    go.textContent = a ? S.update : S.turnon; off.hidden = !a;
    if (a && !msg.textContent) say(S.on);
  }
  boxes.forEach(function (b) { b.addEventListener("change", function () { msg.textContent = ""; if (active() && sel().length) { apply(sel()).then(function () { ls(KEY, sel().join(",")); say(S.saved); }); } }); });
  saved().forEach(function (c) { var b = boxes.filter(function (x) { return x.value === c; })[0]; if (b) b.checked = true; });

  function load() {
    if (sdk) return sdk;
    sdk = new Promise(function (res, rej) {
      window.OneSignalDeferred = window.OneSignalDeferred || [];
      window.OneSignalDeferred.push(function (O) {
        O.init({ appId: APP, serviceWorkerOverrideForTypical: true, serviceWorkerPath: "/push/onesignal/OneSignalSDKWorker.js", serviceWorkerParam: { scope: "/push/onesignal/" }, notifyButton: { enable: false }, autoResubscribe: true })
          .then(function () { OS = O; res(O); }, function (e) { if (/already initiali/i.test(String((e && e.message) || e))) { OS = O; res(O); } else rej(e); });
      });
      var s = document.createElement("script"); s.src = "https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js"; s.defer = true; s.onerror = function () { rej(new Error("blocked")); }; document.head.appendChild(s);
    });
    sdk.catch(function () { sdk = null; });
    return sdk;
  }
  function apply(codes) {
    return load().then(function (O) {
      try {
        CODES.forEach(function (c) { if (codes.indexOf(c) > -1) O.User.addTag("gulf_" + c, "1"); else O.User.removeTag("gulf_" + c); });
        O.User.addTag("glang", ML ? "ml" : "en");
        if (ls("kgr_nt") !== "1") O.User.addTag("lang", "gulf");
      } catch (e) {}
    });
  }
  function enable() {
    var c = sel();
    if (!c.length) { say(S.pick, true); return; }
    if (!env) { say(S.unsup, true); return; }
    if (Notification.permission === "denied") { say(S.blocked, true); return; }
    if (!APP) { say(S.fail, true); return; }
    load().then(function (O) {
      return O.Notifications.requestPermission().then(function () {
        if (!O.Notifications.permission) { say(S.blocked, true); return; }
        return Promise.resolve(O.User.PushSubscription.optIn()).then(function () {
          var n = 0; (function chk() {
            var id = null; try { id = O.User.PushSubscription.id; } catch (e) {}
            if (id) { apply(c).then(function () { ls(KEY, c.join(",")); msg.textContent = ""; paint(); say(S.on); }); }
            else if (n++ < 14) setTimeout(chk, 500); else say(S.fail, true);
          })();
        });
      });
    }).catch(function () { say(S.fail, true); });
  }
  function disable() {
    ls(KEY, null);
    load().then(function (O) {
      try { CODES.forEach(function (c) { O.User.removeTag("gulf_" + c); }); if (ls("kgr_nt") !== "1") O.User.PushSubscription.optOut(); } catch (e) {}
    }).catch(function () {});
    boxes.forEach(function (b) { b.checked = false; }); msg.textContent = ""; paint();
  }
  go.addEventListener("click", enable); off.addEventListener("click", disable);
  fetch("/onesignal.json?" + Date.now(), { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (!j || !j.appId) { card.querySelector(".gp-n").hidden = true; return; }
    APP = j.appId; paint();
    if (env && Notification.permission !== "denied") setTimeout(function () { load().catch(function () {}); }, 2000);
  }).catch(function () { card.querySelector(".gp-n").hidden = true; });
  if (!env) { go.addEventListener("click", function () {}); }

  /* app install */
  var dp = null, ios = /iphone|ipad|ipod/i.test(navigator.userAgent) && !window.MSStream;
  var standalone = (window.matchMedia && matchMedia("(display-mode: standalone)").matches) || navigator.standalone === true;
  if (standalone) { inst.hidden = true; hint.textContent = S.installed; }
  window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); dp = e; });
  window.addEventListener("appinstalled", function () { inst.hidden = true; hint.textContent = S.installed; });
  inst.addEventListener("click", function () {
    if (dp) { var p = dp; dp = null; p.prompt(); return; }
    hint.textContent = ios ? S.ios : S.desk;
  });
  if ("serviceWorker" in navigator) window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); });
  paint();
})();
