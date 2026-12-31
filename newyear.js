/* New Year greeting and colourful fireworks. Shows only on 1 January 2027 (the visitor's own date) and then does nothing. */
(function () {
  function today() { var d = new Date(); return d.getFullYear() === 2027 && d.getMonth() === 0 && d.getDate() === 1; }
  if (window.kgrNY || !today() || window.top !== window || !document.body) return;
  window.kgrNY = 1;
  var root = document.documentElement;
  var st = document.createElement('style');
  st.textContent = '@font-face{font-family:NYScript;src:url(/fonts/ny-script.woff2) format("woff2");font-display:swap}' +
    '@font-face{font-family:NYScriptML;src:url(/fonts/ny-script-ml.woff2) format("woff2");font-display:swap}' +
    '.ny-bar{position:relative;z-index:5;overflow:hidden;text-align:center;padding:10px 14px 14px;color:#fff;border-bottom:2px solid #D8AE45;background:radial-gradient(55% 90% at 12% 10%,rgba(216,174,69,.3),transparent 70%),radial-gradient(55% 90% at 88% 20%,rgba(216,174,69,.24),transparent 70%),linear-gradient(135deg,#07241c,#0f3b2e 50%,#062017)}' +
    'html[data-metal=silver] .ny-bar{border-bottom-color:#AEB8C2;background:linear-gradient(135deg,#1a242d,#3a4754 50%,#161f27)}' +
    '.ny-bar::before{content:"";position:absolute;inset:0;background-image:radial-gradient(1.5px 1.5px at 20px 14px,#fff,transparent),radial-gradient(1px 1px at 70px 52px,#ffe28a,transparent),radial-gradient(1.5px 1.5px at 120px 30px,#f2c85b,transparent),radial-gradient(1px 1px at 160px 70px,#fff3c4,transparent);background-size:180px 84px;animation:nyTw 1.8s ease-in-out infinite alternate}' +
    '.ny-bar b,.ny-bar strong,.ny-bar small{position:relative;display:block}' +
    '.ny-bar b{font:400 clamp(38px,11vw,66px)/1.3 NYScript,cursive;background:linear-gradient(100deg,#d8ae45,#fff6cf 25%,#f2c85b 50%,#fff6cf 75%,#d8ae45);background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:nyShine 5s linear infinite;filter:drop-shadow(0 0 10px rgba(255,205,90,.45))}' +
    'html[lang=ml] .ny-bar b{font:400 clamp(27px,7.6vw,50px)/1.6 NYScriptML,cursive}' +
    '.ny-bar strong{font:800 30px/1.1 system-ui,sans-serif;letter-spacing:.42em;padding-left:.42em;color:#ffd76a;text-shadow:0 0 14px rgba(255,190,60,.8)}' +
    '.ny-bar small{margin-top:4px;font:500 12.5px/1.5 system-ui,sans-serif;color:#d9e8df}' +
    '@keyframes nyTw{from{opacity:.3}to{opacity:1}}@keyframes nyShine{to{background-position:-220% 0}}' +
    '.ny-fw{position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:60}' +
    'html[data-metal=silver] .ny-bar b{background-image:linear-gradient(100deg,#aeb8c2,#fff 25%,#c9d3dd 50%,#fff 75%,#aeb8c2);filter:none}html[data-metal=silver] .ny-bar strong{color:#e4e9ed;text-shadow:none}' +
    '@media (prefers-reduced-motion:reduce){.ny-bar::before,.ny-bar b{animation:none}.ny-fw{display:none}}';
  document.head.appendChild(st);
  var bar = document.createElement('div');
  bar.className = 'ny-bar';
  bar.setAttribute('role', 'note');
  function words() {
    var ml = root.lang === 'ml';
    bar.innerHTML = '<b>' + (ml ? 'പുതുവത്സരാശംസകൾ' : 'Happy New Year') + '</b><strong>2027</strong>' +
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
  var COL = ['#FFD23F', '#FF4FA3', '#22D3EE', '#7CFF6B', '#A66BFF', '#FF7A2F', '#FF4444'];
  function size() { var r = Math.min(window.devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight; c.width = W * r; c.height = H * r; x.setTransform(r, 0, 0, r, 0, 0); }
  size();
  addEventListener('resize', size);
  function pick() { return COL[Math.random() * COL.length | 0]; }
  function burst() {
    var big = Math.random() < 0.5, cx = W * (0.1 + Math.random() * 0.8), cy = H * (0.08 + Math.random() * 0.45);
    var n = big ? 70 : 36, reach = Math.min(W, 700) * (big ? 0.55 : 0.3), col = pick(), col2 = pick();
    for (var i = 0; i < n; i++) {
      var a = i / n * 6.283 + Math.random() * 0.08, inner = i % 3 === 0, v = reach * (inner ? 0.55 : 1) * (0.85 + Math.random() * 0.3);
      P.push({ x: cx, y: cy, vx: Math.cos(a) * v, vy: Math.sin(a) * v, t: 0, life: 1.1 + Math.random() * 0.7, c: inner ? col2 : col, r: big ? 3.4 : 2.4 });
    }
  }
  function frame(t) {
    var dt = Math.min((t - (last || t)) / 1000, 0.05);
    last = t;
    if (!start) start = t;
    /* a lively first few seconds, then an occasional burst so reading is not disturbed */
    if (t >= next) {
      burst();
      next = t + (t - start < 10000 ? 500 : 3500);
      if (!today()) { c.remove(); bar.remove(); return; }
    }
    x.clearRect(0, 0, W, H);
    P = P.filter(function (p) { return (p.t += dt) < p.life; });
    x.lineCap = 'round';
    P.forEach(function (p) {
      var drag = Math.pow(0.12, dt);
      p.vy += 55 * dt; p.vx *= drag; p.vy *= drag; p.x += p.vx * dt; p.y += p.vy * dt;
      var f = 1 - p.t / p.life;
      x.globalAlpha = Math.min(1, f * 1.6);
      x.strokeStyle = x.fillStyle = p.c;
      x.lineWidth = p.r * f + 0.6;
      x.beginPath(); x.moveTo(p.x, p.y); x.lineTo(p.x - p.vx * 0.09, p.y - p.vy * 0.09); x.stroke();
      x.beginPath(); x.arc(p.x, p.y, p.r * (0.45 + 0.55 * f), 0, 6.283); x.fill();
    });
    x.globalAlpha = 1;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
