/* New Year greeting and colourful fireworks. Shows only on 1 January 2027 (the visitor's own date) and then does nothing. */
(function () {
  function today() { var d = new Date(); return d.getFullYear() === 2027 && d.getMonth() === 0 && d.getDate() === 1; }
  if (window.kgrNY || !today() || window.top !== window || !document.body) return;
  window.kgrNY = 1;
  var root = document.documentElement;
  var st = document.createElement('style');
  st.textContent = '@font-face{font-family:NYScript;src:url(/fonts/ny-script.woff2) format("woff2");font-display:swap}' +
    '@font-face{font-family:NYScriptML;src:url(/fonts/ny-script-ml.woff2) format("woff2");font-display:swap}' +
    '.ny-bar{position:relative;z-index:5;overflow:hidden;text-align:center;padding:34px 14px 14px;color:#fff;border-bottom:2px solid #D8AE45;background:radial-gradient(55% 90% at 12% 10%,rgba(216,174,69,.3),transparent 70%),radial-gradient(55% 90% at 88% 20%,rgba(216,174,69,.24),transparent 70%),linear-gradient(135deg,#07241c,#0f3b2e 50%,#062017)}' +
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
    '@media (prefers-reduced-motion:reduce){.ny-bar::before,.ny-bar b{animation:none}}';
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
  if (!x) return;
  var calm = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches), off = false;
  try { off = sessionStorage.getItem('kgr_nyoff') === '1'; } catch (e) {}
  var stop = document.createElement('button');
  stop.type = 'button';
  stop.style.cssText = 'position:absolute;top:8px;right:8px;z-index:2;background:rgba(0,0,0,.25);color:#f6e7b4;border:1px solid rgba(216,174,69,.6);border-radius:20px;font:600 11px system-ui,sans-serif;padding:4px 10px;margin:0;width:auto;min-height:0;cursor:pointer';
  /* soft sounds made in the browser (no audio file). On by default; browsers only let it be heard after the visitor's first tap, click or key press. */
  var ac = null, out = null, noise = null, sound = true;
  try { sound = sessionStorage.getItem('kgr_nysound') !== '0'; } catch (e) {}
  var snd = document.createElement('button');
  snd.type = 'button';
  snd.style.cssText = stop.style.cssText;
  snd.style.right = 'auto';
  snd.style.left = '8px';
  function sndLabel() { var ml = root.lang === 'ml'; snd.textContent = (sound ? '🔊 ' : '🔇 ') + (ml ? 'ശബ്ദം' : 'Sound'); snd.setAttribute('aria-pressed', sound); }
  function tone(kind) {
    if (!sound || off || !ac || document.hidden) return;
    var t = ac.currentTime, g = ac.createGain();
    g.connect(out);
    if (kind === 'whistle') {
      var o = ac.createOscillator();
      o.frequency.setValueAtTime(500, t); o.frequency.exponentialRampToValueAtTime(1500, t + 0.55);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.05, t + 0.1); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.6);
      o.connect(g); o.start(t); o.stop(t + 0.62);
      return;
    }
    function hiss(at, len, type, freq, vol) {
      var src = ac.createBufferSource(), f = ac.createBiquadFilter(), v = ac.createGain();
      src.buffer = noise; f.type = type; f.frequency.value = freq;
      v.gain.setValueAtTime(vol, at); v.gain.exponentialRampToValueAtTime(0.001, at + len);
      src.connect(f); f.connect(v); v.connect(g); src.start(at, Math.random() * 0.5, len);
    }
    hiss(t, 0.7, 'lowpass', 420, 0.9);                                   /* boom */
  }
  function ready() { return ac && ac.state === 'running'; }
  function unlock() {
    var A = window.AudioContext || window.webkitAudioContext;
    if (!A) return;
    if (!ac) {
      ac = new A(); out = ac.createGain(); out.gain.value = 0.35; out.connect(ac.destination);
      noise = ac.createBuffer(1, ac.sampleRate * 1.5, ac.sampleRate);
      var d = noise.getChannelData(0);
      for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }
    ac.resume();
  }
  function first(e) {
    if (e.target === snd || !sound || off || ready()) return;
    unlock();
    setTimeout(function () { tone('boom'); }, 60);
  }
  ['pointerup', 'touchend', 'click', 'keydown'].forEach(function (n) { document.addEventListener(n, first, true); });
  snd.onclick = function () {
    /* sound is on but not started yet: this tap starts it instead of muting */
    if (sound && !ready()) { unlock(); setTimeout(function () { tone('boom'); }, 60); return; }
    sound = !sound;
    try { sessionStorage.setItem('kgr_nysound', sound ? '1' : '0'); } catch (e) {}
    if (sound) { unlock(); setTimeout(function () { tone('boom'); }, 60); }
    sndLabel();
  };
  function label() { stop.textContent = root.lang === 'ml' ? (off ? '🎆 വീണ്ടും' : '✕ നിർത്തുക') : (off ? '🎆 Fireworks' : '✕ Stop'); }
  label();
  c.className = 'ny-fw';
  c.setAttribute('aria-hidden', 'true');
  document.body.appendChild(c);
  if (off) c.hidden = true;
  stop.onclick = function () {
    off = !off; c.hidden = off; label();
    try { sessionStorage.setItem('kgr_nyoff', off ? '1' : '0'); } catch (e) {}
  };
  bar.appendChild(stop);
  if (window.AudioContext || window.webkitAudioContext) { sndLabel(); bar.appendChild(snd); }
  if (window.MutationObserver) new MutationObserver(function () { label(); bar.appendChild(stop); if (window.AudioContext || window.webkitAudioContext) { sndLabel(); bar.appendChild(snd); } }).observe(root, { attributes: true, attributeFilter: ['lang'] });
  var W, H, next = 0, last = 0, start = 0;
  /* each rocket climbs from the bottom, bursts, and its sparks slow down, droop and crackle out, like the real thing */
  var HUE = [45, 12, 335, 275, 195, 120, 32], R = [], F = [], quiet = true;
  function size() { var r = Math.min(window.devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight; c.width = W * r; c.height = H * r; x.setTransform(r, 0, 0, r, 0, 0); }
  size();
  addEventListener('resize', size);
  function rnd(a, b) { return a + Math.random() * (b - a); }
  function hue() { return HUE[Math.random() * HUE.length | 0]; }
  function launch() {
    var x0 = W * rnd(0.12, 0.88), top = H * rnd(0.1, 0.42), g = 420, vy = -Math.sqrt(2 * g * (H - top));
    R.push({ x: x0, y: H + 4, vx: rnd(-30, 30), vy: vy, g: g, h: hue() });
    tone('whistle');
  }
  function explode(k) {
    tone('boom');
    var type = Math.random(), willow = type < 0.2, ring = type > 0.85, big = willow || Math.random() < 0.6;
    var n = (big ? 130 : 75) * (W < 500 ? 0.75 : 1) | 0, sp = Math.min(W, 1250) * (big ? 0.85 : 0.6), h2 = Math.random() < 0.4 ? hue() : k.h;
    for (var i = 0; i < n; i++) {
      var a = Math.random() * 6.283, v = ring ? sp * rnd(0.92, 1) : sp * Math.sqrt(1 - Math.pow(rnd(-1, 1), 2)) * rnd(0.8, 1.05);
      F.push({ x: k.x, y: k.y, px: k.x, py: k.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, t: 0,
        life: willow ? rnd(1.8, 2.8) : rnd(1, 1.9), drag: willow ? 0.16 : 0.07, g: willow ? 75 : 60,
        h: willow ? 42 : (i % 3 ? k.h : h2), tw: Math.random() < (willow ? 0.6 : 0.3), w: big ? rnd(1.6, 2.4) : rnd(1.2, 1.8) });
    }
    if (!calm) F.push({ flash: true, x: k.x, y: k.y, t: 0, life: 0.16, r: big ? 42 : 28, h: k.h });
  }
  function line(x1, y1, x2, y2, col, w) { x.strokeStyle = col; x.lineWidth = w; x.beginPath(); x.moveTo(x1, y1); x.lineTo(x2, y2); x.stroke(); }
  function frame(t) {
    var dt = Math.min((t - (last || t)) / 1000, 0.05);
    last = t;
    if (!start) start = t;
    /* a lively first few seconds, then now and again so reading is not disturbed */
    if (t >= next) {
      launch();
      if (W > 900 && !calm) launch();
      next = t + (calm ? rnd(2500, 4000) : t - start < 12000 ? rnd(350, 800) : rnd(2500, 4500));
      if (!today()) { c.remove(); bar.remove(); return; }
    }
    if (!R.length && !F.length) {
      if (!quiet) { x.clearRect(0, 0, W, H); quiet = true; }
      requestAnimationFrame(frame); return;
    }
    quiet = false;
    /* fade what is already drawn instead of wiping it: this leaves the light trails */
    x.globalCompositeOperation = 'destination-out';
    x.fillStyle = 'rgba(0,0,0,' + (1 - Math.pow(0.0004, dt)) + ')';
    x.fillRect(0, 0, W, H);
    x.globalCompositeOperation = 'lighter';
    x.lineCap = 'round';
    R = R.filter(function (k) {
      var ox = k.x, oy = k.y;
      k.vy += k.g * dt; k.x += k.vx * dt; k.y += k.vy * dt;
      line(ox, oy, k.x, k.y, 'hsl(40,100%,72%)', 2.4);
      if (Math.random() < 0.7) line(k.x, k.y + 6, k.x + rnd(-3, 3), k.y + rnd(9, 18), 'hsla(35,100%,65%,.7)', 1);
      if (k.vy >= -60) { explode(k); return false; }
      return true;
    });
    F = F.filter(function (p) {
      p.t += dt;
      if (p.t >= p.life) return false;
      var q = p.t / p.life;
      if (p.flash) {
        var gr = x.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r);
        gr.addColorStop(0, 'hsla(' + p.h + ',100%,92%,' + (0.45 * (1 - q)) + ')'); gr.addColorStop(1, 'hsla(' + p.h + ',100%,60%,0)');
        x.fillStyle = gr; x.fillRect(p.x - p.r, p.y - p.r, p.r * 2, p.r * 2);
        return true;
      }
      p.px = p.x; p.py = p.y;
      var d = Math.pow(p.drag, dt);
      p.vx *= d; p.vy = p.vy * d + p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt;
      if (p.tw && q > 0.55 && Math.random() < 0.45) return true;           /* crackle */
      var light = q < 0.12 ? 92 : 68 - q * 18, alpha = q < 0.6 ? 1 : (1 - q) / 0.4;
      var col = 'hsla(' + p.h + ',100%,' + light + '%,' + alpha + ')';
      line(p.px, p.py, p.x, p.y, col, p.w * (1 - q * 0.5));
      x.fillStyle = col; x.fillRect(p.x - 1, p.y - 1, 2, 2);
      return true;
    });
    x.globalCompositeOperation = 'source-over';
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
