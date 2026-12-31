/* New Year greeting and gentle gold fireworks. Shows only on 1 January 2027 (the visitor's own date) and then does nothing. */
(function () {
  function today() { var d = new Date(); return d.getFullYear() === 2027 && d.getMonth() === 0 && d.getDate() === 1; }
  if (window.kgrNY || !today() || window.top !== window || !document.body) return;
  window.kgrNY = 1;
  var root = document.documentElement;
  var st = document.createElement('style');
  st.textContent = '.ny-bar{position:relative;z-index:5;text-align:center;padding:9px 14px 11px;font:700 16px/1.4 Georgia,serif;color:#FFE9A8;background:linear-gradient(90deg,#4a0f1f,#7a1c2e 50%,#4a0f1f);border-bottom:2px solid #D8AE45}' +
    '.ny-bar small{display:block;font:500 12px/1.4 system-ui,sans-serif;color:#F6DDE0}' +
    '.ny-bar b::before,.ny-bar b::after{content:"\\2726  \\2727  \\2726";display:inline-block;margin:0 8px;font-size:11px;color:#F2C85B;white-space:pre;animation:nyTw 1.6s ease-in-out infinite alternate}' +
    '@keyframes nyTw{from{opacity:.35}to{opacity:1}}' +
    '.ny-fw{position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:60}' +
    '@media (prefers-reduced-motion:reduce){.ny-bar b::before,.ny-bar b::after{animation:none}.ny-fw{display:none}}';
  document.head.appendChild(st);
  var bar = document.createElement('div');
  bar.className = 'ny-bar';
  bar.setAttribute('role', 'note');
  function words() {
    var ml = root.lang === 'ml';
    bar.innerHTML = '<b>' + (ml ? 'പുതുവത്സരാശംസകൾ 2027' : 'Happy New Year 2027') + '</b>' +
      '<small>' + (ml ? 'ഐശ്വര്യം നിറഞ്ഞ ഒരു വർഷം ആശംസിക്കുന്നു' : 'Wishing you a golden year ahead') + '</small>';
  }
  words();
  if (window.MutationObserver) new MutationObserver(words).observe(root, { attributes: true, attributeFilter: ['lang'] });
  document.body.insertBefore(bar, document.body.firstChild);

  var c = document.createElement('canvas'), x = c.getContext && c.getContext('2d');
  if (!x || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
  c.className = 'ny-fw';
  c.setAttribute('aria-hidden', 'true');
  document.body.appendChild(c);
  var W, H, P = [], next = 0, last = 0, start = 0;
  var COL = ['#F2C85B', '#FFE9A8', '#D8AE45', '#E8566F', '#4FBF9A'];
  function size() { var r = Math.min(window.devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight; c.width = W * r; c.height = H * r; x.setTransform(r, 0, 0, r, 0, 0); }
  size();
  addEventListener('resize', size);
  function burst() {
    var cx = W * (0.12 + Math.random() * 0.76), cy = H * (0.1 + Math.random() * 0.35), col = COL[Math.random() * COL.length | 0];
    for (var i = 0; i < 34; i++) {
      var a = i / 34 * 6.283, v = 50 + Math.random() * 70;
      P.push({ x: cx, y: cy, vx: Math.cos(a) * v, vy: Math.sin(a) * v, t: 0, life: 1 + Math.random() * 0.6, c: col });
    }
  }
  function frame(t) {
    var dt = Math.min((t - (last || t)) / 1000, 0.05);
    last = t;
    if (!start) start = t;
    /* a lively first few seconds, then an occasional burst so reading is not disturbed */
    if (t >= next) { burst(); next = t + (t - start < 8000 ? 700 : 6000); if (!today()) { c.remove(); bar.remove(); return; } }
    x.clearRect(0, 0, W, H);
    P = P.filter(function (p) { return (p.t += dt) < p.life; });
    P.forEach(function (p) {
      p.vy += 40 * dt; p.vx *= 0.985; p.vy *= 0.985; p.x += p.vx * dt; p.y += p.vy * dt;
      x.globalAlpha = 0.95 * (1 - p.t / p.life);
      x.fillStyle = p.c;
      x.beginPath(); x.arc(p.x, p.y, 2.6, 0, 6.283); x.fill();
    });
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
