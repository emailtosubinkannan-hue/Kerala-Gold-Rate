/* Page background: drifting glow (CSS) plus slow floating gold dust, the same as the home page. Respects reduced motion. */
(function () {
  if (!document.body || !window.HTMLCanvasElement) return;
  var cv = document.createElement('canvas'); cv.id = 'bgdust'; cv.setAttribute('aria-hidden', 'true');
  document.body.insertBefore(cv, document.body.firstChild);
  var cx = cv.getContext && cv.getContext('2d'); if (!cx) return;
  var rm = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var md = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : { matches: false };
  var dpr = Math.min(2, window.devicePixelRatio || 1), W = 0, H = 0, ps = [], run = false, raf = 0;
  function mk(init) { return { x: Math.random() * W, y: init ? Math.random() * H : H + 10, r: .8 + Math.random() * 2, v: .12 + Math.random() * .28, a: .35 + Math.random() * .5, ph: Math.random() * 6.28, s: .5 + Math.random() }; }
  function size() {
    var w = window.innerWidth, h = window.innerHeight; if (!w || !h) return;
    var wide = Math.abs(w - W) > 20 || !ps.length; W = w; H = h; cv.width = w * dpr; cv.height = h * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (wide) { var n = Math.max(18, Math.min(48, Math.round(w * h / 14000))); ps = []; for (var i = 0; i < n; i++) ps.push(mk(true)); }
  }
  function frame(t) {
    cx.clearRect(0, 0, W, H); var dk = md.matches, k = dk ? 1 : .8; cx.fillStyle = dk ? '#F3D98B' : '#B07F12';
    for (var i = 0; i < ps.length; i++) {
      var p = ps[i]; p.y -= p.v; p.x += Math.sin(t / 2000 * p.s + p.ph) * .16;
      if (p.y < -10) { ps[i] = mk(false); continue; }
      var tw = .5 + .5 * Math.sin(t / 600 * p.s + p.ph); cx.globalAlpha = p.a * tw * k;
      cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.283); cx.fill();
      if (p.r > 2.0) { cx.globalAlpha = p.a * tw * k * .7; cx.fillRect(p.x - p.r * 2.3, p.y - .4, p.r * 4.6, .8); cx.fillRect(p.x - .4, p.y - p.r * 2.3, .8, p.r * 4.6); }
    }
    cx.globalAlpha = 1; if (run) raf = requestAnimationFrame(frame);
  }
  function start() { if (run || rm.matches) return; run = true; raf = requestAnimationFrame(frame); }
  function stop() { run = false; cancelAnimationFrame(raf); }
  size();
  if (rm.matches) frame(0); else start();
  window.addEventListener('resize', function () { size(); if (rm.matches) frame(0); });
  document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else start(); });
})();
