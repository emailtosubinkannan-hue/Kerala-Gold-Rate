"""Home page card: the Kerala board rate shown in another currency. A conversion, not a shop price abroad."""
import json
import re

# code, flag, English, Malayalam, units per US dollar when no live figure (official pegs; others ECB 29 Dec 2026), decimals, Gulf page
CUR = [
    ("AED", "🇦🇪", "UAE Dirham", "യുഎഇ ദിർഹം", 3.6725, 2, ("uae", "UAE", "യുഎഇ")),
    ("SAR", "🇸🇦", "Saudi Riyal", "സൗദി റിയാൽ", 3.75, 2, ("saudi", "Saudi", "സൗദി")),
    ("QAR", "🇶🇦", "Qatari Riyal", "ഖത്തർ റിയാൽ", 3.64, 2, ("qatar", "Qatar", "ഖത്തർ")),
    ("KWD", "🇰🇼", "Kuwaiti Dinar", "കുവൈറ്റ് ദിനാർ", 0.307, 3, ("kuwait", "Kuwait", "കുവൈറ്റ്")),
    ("OMR", "🇴🇲", "Omani Rial", "ഒമാനി റിയാൽ", 0.3845, 3, ("oman", "Oman", "ഒമാൻ")),
    ("BHD", "🇧🇭", "Bahraini Dinar", "ബഹ്റൈൻ ദിനാർ", 0.376, 3, ("bahrain", "Bahrain", "ബഹ്റൈൻ")),
    ("USD", "🇺🇸", "US Dollar", "യുഎസ് ഡോളർ", 1.0, 2, None),
    ("GBP", "🇬🇧", "British Pound", "ബ്രിട്ടീഷ് പൗണ്ട്", 0.78236, 2, None),
    ("EUR", "🇪🇺", "Euro", "യൂറോ", 0.93791, 2, None),
    ("SGD", "🇸🇬", "Singapore Dollar", "സിംഗപ്പൂർ ഡോളർ", 1.3003, 2, None),
    ("AUD", "🇦🇺", "Australian Dollar", "ഓസ്ട്രേലിയൻ ഡോളർ", 1.5368, 2, None),
    ("CAD", "🇨🇦", "Canadian Dollar", "കനേഡിയൻ ഡോളർ", 1.4384, 2, None),
]


def bi(en, ml):
    return f'<span class="bi"><span class="s-en">{en}</span><span class="s-ml" lang="ml">{ml}</span></span>'


def block(rate):
    with open("global.json", encoding="utf-8") as f:
        g = json.load(f)
    inr = g["usdinr"][max(g["usdinr"])]
    live = (g.get("fx") or {}).get("r") or {}
    r24 = int(rate * 24 / 22 + 0.5)
    opts, rows = [], {}
    for code, flag, en, ml, fallback, dec, gulf in CUR:
        per = live.get(code, fallback)
        v = [f"{x / inr * per:,.{dec}f}" for x in (rate, rate * 8, r24, r24 * 8)]
        rows[code] = v + ([gulf[0], gulf[1], gulf[2]] if gulf else [])
        opts.append(f'<option value="{code}" data-en="{flag} {code} · {en}" data-ml="{flag} {ml}">{flag} {code} · {en}</option>')
    a = rows["AED"]

    def tile(k, i):
        return (f'<div class="fxt"><small>{k}</small><b><i class="fxc">AED</i> <span id="fx{i}">{a[i]}</span></b><small>{bi("per gram", "ഒരു ഗ്രാം")}</small>'
                f'<em><i class="fxc">AED</i> <span id="fx{i + 1}">{a[i + 1]}</span></em><small>{bi("1 pavan (8 g)", "1 പവൻ (8 ഗ്രാം)")}</small></div>')

    return (
        '<section class="fxs" aria-labelledby="fx-t"><div class="card">\n'
        f'<h2 id="fx-t" class="sub-h fxh">{bi("Kerala gold rate in your currency", "കേരള സ്വർണവില നിങ്ങളുടെ കറൻസിയിൽ")}</h2>\n'
        f'<select id="fxsel" aria-label="Choose country or currency">{"".join(opts)}</select>\n'
        f'<div class="fxg">{tile("22K (916)", 0)}{tile("24K", 2)}</div>\n'
        f'<p class="fxn">{bi("Converted from the Kerala board rate. Shop prices abroad differ; making charge and tax are extra.", "കേരള ബോർഡ് നിരക്ക് മറ്റു കറൻസിയിലാക്കിയതാണ്. വിദേശത്തെ കടകളിലെ വില വ്യത്യസ്തമാണ്; പണിക്കൂലിയും നികുതിയും പുറമെ.")}</p>\n'
        f'<p class="fxn" id="fxl"><a id="fxa" href="uae-gold-rate-today.html">{bi("See the <span class=fxe>UAE</span> shop rate", "<span class=fxm>യുഎഇ</span> കടകളിലെ നിരക്ക് കാണുക")}</a></p>\n'
        f'<script type="application/json" id="fxd">{json.dumps(rows, ensure_ascii=False)}</script>\n'
        "<script>(function(){var s=document.getElementById('fxsel'),d=JSON.parse(document.getElementById('fxd').textContent),h=document.documentElement;"
        "function names(){var k=h.lang==='ml'?'data-ml':'data-en';[].forEach.call(s.options,function(o){o.textContent=o.getAttribute(k)})}"
        "var anim=window.requestAnimationFrame&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);"
        "function roll(e,to){cancelAnimationFrame(e._r);clearTimeout(e._t);var a=parseFloat(e.textContent.replace(/,/g,''))||0,b=parseFloat(to.replace(/,/g,'')),n=(to.split('.')[1]||'').length,t0;"
        "if(!anim||a===b){e.textContent=to;return}"
        "function step(t){t0=t0||t;var p=Math.min((t-t0)/700,1),v=a+(b-a)*(1-Math.pow(1-p,3));e.textContent=p<1?v.toLocaleString('en-US',{minimumFractionDigits:n,maximumFractionDigits:n}):to;if(p<1)e._r=requestAnimationFrame(step)}"
        "e._r=requestAnimationFrame(step);e._t=setTimeout(function(){e.textContent=to},900)}"
        "function show(c){var r=d[c];if(!r)return;s.value=c;for(var i=0;i<4;i++)roll(document.getElementById('fx'+i),r[i]);"
        "[].forEach.call(document.querySelectorAll('.fxc'),function(e){e.textContent=c});var l=document.getElementById('fxl');l.hidden=!r[4];"
        "if(r[4]){document.getElementById('fxa').href=r[4]+'-gold-rate-today.html';l.querySelector('.fxe').textContent=r[5];l.querySelector('.fxm').textContent=r[6]}}"
        "s.onchange=function(){show(s.value);try{localStorage.setItem('kgr_cur',s.value)}catch(e){}};names();"
        "new MutationObserver(names).observe(h,{attributes:true,attributeFilter:['lang']});"
        "try{show(localStorage.getItem('kgr_cur')||'AED')}catch(e){}})()</script>\n"
        "</div></section>"
    )


def apply(text, rate):
    return re.sub(r"<!--FX:start-->.*?<!--FX:end-->", lambda m: f"<!--FX:start-->\n{block(rate)}\n<!--FX:end-->", text, count=1, flags=re.S)
