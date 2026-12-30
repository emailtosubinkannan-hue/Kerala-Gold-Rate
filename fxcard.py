"""Home page card: the Kerala board rate shown in another currency. A conversion, not a shop price abroad."""
import json
import re

import pages_gen as pg
from gulf_country_gen import _karats

# code, flag, English, Malayalam, units per US dollar when no live figure (official pegs; others ECB 29 Dec 2026), decimals, Gulf page
CUR = [
    ("INR", "🇮🇳", "Indian Rupee (India)", "ഇന്ത്യൻ രൂപ (ഇന്ത്യ)", None, 0, None),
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


# Gulf currency -> (country code in the shop rate feed, official peg used on that country's page)
GULF = {"AED": "AE", "SAR": "SA", "QAR": "QA", "KWD": "KW", "OMR": "OM", "BHD": "BH"}


def _shop(code, rate, r24, inr, shops, world, per):
    """[local, rupees, difference, cheaper] for 1 g then 8 g, for 22K and 24K, worked out as on the Gulf pages."""
    _, _, _, _, peg, dec, _ = next(c for c in CUR if c[0] == code)
    p = shops.get(GULF.get(code))
    if p:
        kt = _karats(p)
    elif code in GULF:
        return None
    else:   # world market price of the metal in this currency (US$ per troy ounce -> per gram)
        kt, peg = {k: (world / 31.1034768 * k / 24 * per,) for k in (22, 24)}, per
    out = []
    for k, kerala in ((22, rate), (24, r24)):
        loc = kt[k][0]
        rup = loc * inr / peg
        for w in (1, 8):
            diff = (kerala - rup) * w
            out += [pg.inr(loc * w) if code == "INR" else f"{loc * w:,.{dec}f}", pg.inr(rup * w), pg.inr(abs(diff)), 1 if diff >= 0 else 0]
    return out


def block(rate):
    with open("global.json", encoding="utf-8") as f:
        g = json.load(f)
    inr = g["usdinr"][max(g["usdinr"])]
    live = (g.get("fx") or {}).get("r") or {}
    r24 = int(rate * 24 / 22 + 0.5)
    opts, rows = [], {}
    wday = max(g["gold"])
    world = float(g["gold"][wday])
    wsrc = (g.get("sources") or {}).get("gold", "")
    gulf_feed = g.get("gulf") or {}
    shops, sdate = gulf_feed.get("r") or {}, gulf_feed.get("date")
    for code, flag, en, ml, fallback, dec, gulf in CUR:
        per = inr if code == "INR" else live.get(code, fallback)
        v = [pg.inr(x) if code == "INR" else f"{x / inr * per:,.{dec}f}" for x in (rate, rate * 8, r24, r24 * 8)]
        rows[code] = v + ([gulf[0], gulf[1], gulf[2]] if gulf else ["", "", ""]) + [_shop(code, rate, r24, inr, shops, world, per)]
        opts.append(f'<option value="{code}" data-en="{flag} {code} · {en}" data-ml="{flag} {ml}">{flag} {code} · {en}</option>')
    a = rows["AED"]

    def tile(k, i):
        return (f'<div class="fxt"><small>{k}</small><b><i class="fxc">AED</i> <span id="fx{i}">{a[i]}</span></b><small>{bi("per gram", "ഒരു ഗ്രാം")}</small>'
                f'<em><i class="fxc">AED</i> <span id="fx{i + 1}">{a[i + 1]}</span></em><small>{bi("1 pavan (8 g)", "1 പവൻ (8 ഗ്രാം)")}</small></div>')

    first = a[7] or ["—", "—", "—", 1] * 4

    def stile(k, n):
        def part(j, unit):
            x = first[n * 8 + j * 4:n * 8 + j * 4 + 4]
            i = f"fs{n * 2 + j}"
            return (f'<b class="fxp{j}"><i class="fxc">AED</i> <span id="{i}l">{x[0]}</span></b><strong>= ₹<span id="{i}r">{x[1]}</span></strong><small>{unit}</small>'
                    f'<span class="fxd {"less" if x[3] else "more"}" id="{i}d">₹<span id="{i}v">{x[2]}</span> '
                    f'<span class="fxlo">{bi("less than Kerala", "കേരളത്തേക്കാൾ കുറവ്")}</span><span class="fxhi">{bi("more than Kerala", "കേരളത്തേക്കാൾ കൂടുതൽ")}</span></span>')

        return f'<div class="fxt"><small>{k}</small>{part(0, bi("per gram", "ഒരു ഗ്രാം"))}{part(1, bi("1 pavan (8 g)", "1 പവൻ (8 ഗ്രാം)"))}</div>'

    when = pg.dlabel(sdate, "en") if sdate else ""
    when_ml = pg.dlabel(sdate, "ml") if sdate else ""
    shop = ('<div id="fxshop">'
            f'<p class="fxh2 fxg1">{bi("Shop rate in <span class=fxe>UAE</span> in rupees", "<span class=fxm>യുഎഇ</span> കടകളിലെ നിരക്ക് രൂപയിൽ")}</p>'
            f'<p class="fxh2 fxw1" hidden>{bi("World market price in rupees", "ലോകവിപണി വില രൂപയിൽ")}</p>'
            f'<div class="fxg">{stile("22K (916)", 0)}{stile("24K", 1)}</div>'
            f'<p class="fxn fxg1">{bi(f"Gulf shop rate: {when} (GoodReturns). VAT, making charge and import duty are extra.", f"ഗൾഫ് കടകളിലെ നിരക്ക്: {when_ml} (GoodReturns). വാറ്റ്, പണിക്കൂലി, ഇറക്കുമതി തീരുവ എന്നിവ പുറമെ.")}</p>'
            f'<p class="fxn fxw1" hidden>{bi(f"World gold price on {pg.dlabel(wday, 'en')} ({wsrc}), not a shop price. Kerala\'s rate also carries import duty and local costs.", f"{pg.dlabel(wday, 'ml')}-ലെ ലോകവിപണി സ്വർണവില ({wsrc}); കടയിലെ വിലയല്ല. കേരള നിരക്കിൽ ഇറക്കുമതി തീരുവയും പ്രാദേശിക ചെലവുകളും കൂടി ഉൾപ്പെടുന്നു.")}</p></div>\n')

    return (
        '<section class="blk fxs" aria-labelledby="fx-t">\n'
        f'<h2 id="fx-t">{bi("Kerala gold rate in your currency", "കേരള സ്വർണവില നിങ്ങളുടെ കറൻസിയിൽ")}</h2>\n<div class="card">\n'
        f'<select id="fxsel" aria-label="Choose country or currency"><option value="" data-en="Choose your country" data-ml="രാജ്യം തിരഞ്ഞെടുക്കൂ">Choose your country</option>{"".join(opts)}</select>\n'
        '<div id="fxbody" hidden>\n'
        f'<div class="fxg">{tile("22K (916)", 0)}{tile("24K", 2)}</div>\n'
        f'<p class="fxn fxin">{bi("This is the Kerala board rate. Making charge and 3% GST are extra.", "ഇത് കേരള ബോർഡ് നിരക്കാണ്. പണിക്കൂലിയും 3% GST-യും പുറമെ.")}</p>\n'
        f'<p class="fxn fxab">{bi("Converted from the Kerala board rate. Shop prices abroad differ; making charge and tax are extra.", "കേരള ബോർഡ് നിരക്ക് മറ്റു കറൻസിയിലാക്കിയതാണ്. വിദേശത്തെ കടകളിലെ വില വ്യത്യസ്തമാണ്; പണിക്കൂലിയും നികുതിയും പുറമെ.")}</p>\n'
        + shop +
        f'<p class="fxn" id="fxl"><a id="fxa" href="uae-gold-rate-today.html">{bi("See the <span class=fxe>UAE</span> shop rate", "<span class=fxm>യുഎഇ</span> കടകളിലെ നിരക്ക് കാണുക")}</a></p>\n'
        f'</div>\n<script type="application/json" id="fxd">{json.dumps(rows, ensure_ascii=False)}</script>\n'
        "<script>(function(){var s=document.getElementById('fxsel'),d=JSON.parse(document.getElementById('fxd').textContent),h=document.documentElement;"
        "function names(){var k=h.lang==='ml'?'data-ml':'data-en';[].forEach.call(s.options,function(o){o.textContent=o.getAttribute(k)})}"
        "var anim=window.requestAnimationFrame&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);"
        "function roll(e,to){cancelAnimationFrame(e._r);clearTimeout(e._t);var a=parseFloat(e.textContent.replace(/,/g,''))||0,b=parseFloat(to.replace(/,/g,'')),n=(to.split('.')[1]||'').length,t0;"
        "if(!anim||a===b){e.textContent=to;return}"
        "function step(t){t0=t0||t;var p=Math.min((t-t0)/700,1),v=a+(b-a)*(1-Math.pow(1-p,3));e.textContent=p<1?v.toLocaleString(s.value==='INR'||e.id.slice(-1)==='r'||e.id.slice(-1)==='v'?'en-IN':'en-US',{minimumFractionDigits:n,maximumFractionDigits:n}):to;if(p<1)e._r=requestAnimationFrame(step)}"
        "e._r=requestAnimationFrame(step);e._t=setTimeout(function(){e.textContent=to},900)}"
        "function show(c){var r=d[c];document.getElementById('fxbody').hidden=!r;if(!r)return;for(var i=0;i<4;i++)roll(document.getElementById('fx'+i),r[i]);"
        "[].forEach.call(document.querySelectorAll('.fxc'),function(e){e.textContent=c==='INR'?'₹':c});document.getElementById('fxbody').className=c==='INR'?'in':'';var l=document.getElementById('fxl');l.hidden=!r[4];var x=r[7];document.getElementById('fxshop').hidden=!x;[].forEach.call(document.querySelectorAll('.fxg1'),function(e){e.hidden=!r[4]});[].forEach.call(document.querySelectorAll('.fxw1'),function(e){e.hidden=!!r[4]});"
        "if(x){for(var k=0;k<4;k++){var o=k*4,p='fs'+k;roll(document.getElementById(p+'l'),x[o]);roll(document.getElementById(p+'r'),x[o+1]);roll(document.getElementById(p+'v'),x[o+2]);document.getElementById(p+'d').className='fxd '+(x[o+3]?'less':'more')}}"
        "if(r[4]){document.getElementById('fxa').href=r[4]+'-gold-rate-today.html';[].forEach.call(document.querySelectorAll('.fxe'),function(e){e.textContent=r[5]});[].forEach.call(document.querySelectorAll('.fxm'),function(e){e.textContent=r[6]})}}"
        "s.onchange=function(){show(s.value)};names();"
        "new MutationObserver(names).observe(h,{attributes:true,attributeFilter:['lang']});"
        "s.value=''})()</script>\n"
        "</div></section>"
    )


def apply(text, rate):
    return re.sub(r"<!--FX:start-->.*?<!--FX:end-->", lambda m: f"<!--FX:start-->\n{block(rate)}\n<!--FX:end-->", text, count=1, flags=re.S)
