/* Glitter: tiny twinkling gold sparkles behind the page and in the green header band.
   Drawn on canvases that sit behind all content, so the layout, colours and spacing do not change.
   It is small and slow, so it plays even when the system asks to reduce motion (as the home page does); it pauses when the tab is hidden. */
(function () {
  if (!document.body || !window.HTMLCanvasElement) return;
  var rm = { matches: false };
  var md = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : { matches: false };
  var dpr = Math.min(2, window.devicePixelRatio || 1), layers = [], run = false, raf = 0;

  function Layer(cv, sizeFn, density, header) {
    var cx = cv.getContext && cv.getContext('2d'); if (!cx) return;
    var L = { cv: cv, cx: cx, W: 0, H: 0, ps: [] };
    function mk(init) {
      return { x: Math.random() * L.W, y: init ? Math.random() * L.H : L.H + 8, r: .7 + Math.random() * 1.9, v: .06 + Math.random() * .2,
               a: .5 + Math.random() * .5, ph: Math.random() * 6.28, s: .5 + Math.random() * 1.1 };
    }
    L.mk = mk;
    L.size = function () {
      var d = sizeFn(); if (!d.w || !d.h) return;
      var wide = Math.abs(d.w - L.W) > 20 || Math.abs(d.h - L.H) > 60 || !L.ps.length; L.W = d.w; L.H = d.h;
      cv.width = d.w * dpr; cv.height = d.h * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (wide) { var n = Math.max(header ? 14 : 22, Math.min(header ? 70 : 120, Math.round(d.w * d.h / density))); L.ps = []; for (var i = 0; i < n; i++) L.ps.push(mk(true)); }
    };
    L.draw = function (t) {
      var W = L.W, H = L.H, sc = W > 1000 ? 1.6 : W > 700 ? 1.25 : 1, th = document.documentElement.getAttribute('data-theme'), dk = header || (th ? th === 'dark' : md.matches), k = dk ? 1 : .85; cx.clearRect(0, 0, W, H); cx.fillStyle = dk ? '#F3D98B' : '#B07F12';
      for (var i = 0; i < L.ps.length; i++) {
        var p = L.ps[i]; p.y -= p.v; p.x += Math.sin(t / 2200 * p.s + p.ph) * .12;
        if (p.y < -10) { L.ps[i] = mk(false); continue; }
        var tw = Math.sin(t / 700 * p.s + p.ph); tw = tw > 0 ? tw * tw * tw : 0;      /* sharp twinkle: mostly dim, brief bright flashes */
        var a = p.a * (.18 + .82 * tw) * k; cx.globalAlpha = a;
        cx.beginPath(); cx.arc(p.x, p.y, p.r * sc * (.7 + .5 * tw), 0, 6.283); cx.fill();
        if (p.r > 1.2 && tw > .15) {                                                  /* four-point glint */
          var g = p.r * sc * (2.2 + 3 * tw); cx.globalAlpha = a * .8; cx.fillRect(p.x - g, p.y - .4, g * 2, .8); cx.fillRect(p.x - .4, p.y - g, .8, g * 2);
        }
      }
      cx.globalAlpha = 1;
    };
    layers.push(L); L.size(); return L;
  }

  function frame(t) { for (var i = 0; i < layers.length; i++) layers[i].draw(t); if (run) raf = requestAnimationFrame(frame); }
  function start() { if (run || rm.matches) return; run = true; raf = requestAnimationFrame(frame); }
  function stop() { run = false; cancelAnimationFrame(raf); }

  /* behind the whole page: above the page background colour, below every piece of content */
  var pv = document.createElement('canvas'); pv.setAttribute('aria-hidden', 'true');
  pv.style.cssText = 'position:fixed;left:0;top:0;width:100%;height:100%;z-index:-1;pointer-events:none';
  document.body.insertBefore(pv, document.body.firstChild);
  Layer(pv, function () { return { w: window.innerWidth, h: window.innerHeight }; }, 9000, false);

  /* inside the green header band, behind its text */
  var hd = document.querySelector('header.top'), hl = null;
  if (hd) {
    if (getComputedStyle(hd).position === 'static') hd.style.position = 'relative';
    hd.style.isolation = 'isolate';
    var hc = document.createElement('canvas'); hc.setAttribute('aria-hidden', 'true');
    hc.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;z-index:-1;pointer-events:none';
    hd.insertBefore(hc, hd.firstChild);
    hl = Layer(hc, function () { return { w: hd.clientWidth, h: hd.clientHeight }; }, 4000, true);
  }

  function resize() { for (var i = 0; i < layers.length; i++) layers[i].size(); if (rm.matches) frame(0); }
  window.addEventListener('resize', resize);
  if (hd && 'ResizeObserver' in window) new ResizeObserver(function () { if (hl) hl.size(); if (rm.matches) frame(0); }).observe(hd);
  document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else start(); });
  if (rm.matches) frame(0); else start();
})();

/* 1 January 2027 only: New Year greeting */
(function(){var d=new Date();if(d.getFullYear()===2027&&d.getMonth()===0&&d.getDate()===1&&document.head){var s=document.createElement('script');s.src='/newyear.js?v=3';document.head.appendChild(s)}})();
