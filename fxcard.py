"""Home page card: the Kerala board rate shown in another currency. A conversion, not a shop price abroad."""
import json
import re

import pages_gen as pg
from gulf_country_gen import _karats

# code, flag, English, Malayalam, units per US dollar when no live figure (official pegs; others ECB 29 Dec 2026), decimals, Gulf page
CUR = [
    ("INR", "🇮🇳", "Indian Rupee", "ഇന്ത്യൻ രൂപ (ഇന്ത്യ)", None, 0, None),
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


WEIGHTS = [(1, "1 gram", "1 ഗ്രാം"), (8, "1 pavan (8 g)", "1 പവൻ (8 ഗ്രാം)"), (10, "10 g", "10 ഗ്രാം"), (16, "2 pavan", "2 പവൻ"),
           (20, "20 g", "20 ഗ്രാം"), (30, "30 g", "30 ഗ്രാം"), (32, "4 pavan", "4 പവൻ"), (40, "40 g", "40 ഗ്രാം"), (64, "8 pavan", "8 പവൻ"), (100, "100 g", "100 ഗ്രാം")]

JS = """(function(){var s=document.getElementById('fxsel'),W=document.getElementById('fxw'),d=JSON.parse(document.getElementById('fxd').textContent),D=d.c,h=document.documentElement,k=0;
function $(i){return document.getElementById(i)}
function all(q,f){[].forEach.call(document.querySelectorAll(q),f)}
function names(){var a=h.lang==='ml'?'data-ml':'data-en';all('#fxsel option,#fxw option',function(o){o.textContent=o.getAttribute(a)})}
function inr(v){return Math.round(v).toLocaleString('en-IN')}
var anim=window.requestAnimationFrame&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
function roll(e,to,fmt){cancelAnimationFrame(e._r);clearTimeout(e._t);var a=e._v||0,t0;e._v=to;
if(!anim||a===to){e.textContent=fmt(to);return}
function step(t){t0=t0||t;var p=Math.min((t-t0)/700,1);e.textContent=fmt(a+(to-a)*(1-Math.pow(1-p,3)));if(p<1)e._r=requestAnimationFrame(step)}
e._r=requestAnimationFrame(step);e._t=setTimeout(function(){e.textContent=fmt(to)},900)}
function show(){var c=s.value,x=D[c],on=!!(x&&(x[1]||!x[2]));$('fxbody').hidden=!x;all('.fxo',function(e){e.hidden=!x});if(!x)return;
var w=+W.value,I=c==='INR',dec=x[0],gulf=x[2],shop=x[1];
function money(v){return I?'₹'+inr(v):c+' '+v.toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec})}
var ik=d.k[k]*w,ks=I?ik:d.k[k]/d.r*x[3]*w;
all('.fxg1',function(e){e.hidden=!gulf});all('.fxw1',function(e){e.hidden=!!gulf});$('fxbody').className=I?'in':'';
$('fxl').hidden=!gulf;if(gulf){$('fxa').href=gulf[0]+'-gold-rate-today.html';all('.fxe',function(e){e.textContent=gulf[1]});all('.fxm',function(e){e.textContent=gulf[2]})}
roll($('fxk'),ks,money);roll($('fxki'),ik,function(v){return I?'':'₹'+inr(v)});
$('fxshop').hidden=$('fxdf').hidden=!on||!shop;$('fxno').hidden=!!shop;if(!shop)return;
var sl=shop[k]*w,is=sl*d.r/x[3],df=ik-is;
roll($('fxs'),sl,money);roll($('fxsi'),is,function(v){return I?'':'≈ ₹'+inr(v)});
$('fxdf').className='fxd '+(df>=0?'less':'more');roll($('fxdv'),Math.abs(df),function(v){return'₹'+inr(v)});$('fxdp').textContent='('+(Math.abs(df)/ik*100).toFixed(1)+'%)'}
s.onchange=W.onchange=show;
function here(){try{var z=Intl.DateTimeFormat().resolvedOptions().timeZone,m={INR:'Asia/(Kolkata|Calcutta)',AED:'Asia/Dubai',SAR:'Asia/Riyadh',QAR:'Asia/Qatar',KWD:'Asia/Kuwait',OMR:'Asia/Muscat',BHD:'Asia/Bahrain',GBP:'Europe/(London|Belfast)',SGD:'(Asia/)?Singapore',AUD:'Australia/.+',
CAD:'America/(Toronto|Vancouver|Edmonton|Winnipeg|Halifax|Montreal|Regina|St_Johns|Moncton|Whitehorse|Iqaluit)',USD:'America/(New_York|Chicago|Denver|Los_Angeles|Phoenix|Anchorage|Detroit|Boise|Juneau|Indiana/.+|Kentucky/.+|North_Dakota/.+)|Pacific/Honolulu',
EUR:'Europe/(Paris|Berlin|Madrid|Rome|Amsterdam|Brussels|Vienna|Dublin|Lisbon|Athens|Helsinki|Luxembourg|Bratislava|Ljubljana|Tallinn|Riga|Vilnius|Malta|Zagreb)|Asia/Nicosia'};
for(var c in m)if(new RegExp('^('+m[c]+')$').test(z))return c}catch(e){}return''}
all('.fxk button',function(b){b.onclick=function(){k=+b.getAttribute('data-k');all('.fxk button',function(o){o.className=o===b?'on':''});show()}});
names();new MutationObserver(names).observe(h,{attributes:true,attributeFilter:['lang']});W.value='8';s.value=here();show()})()"""


def block(rate):
    with open("global.json", encoding="utf-8") as f:
        g = json.load(f)
    inr = g["usdinr"][max(g["usdinr"])]
    live = (g.get("fx") or {}).get("r") or {}
    r24 = int(rate * 24 / 22 + 0.5)
    wday = max(g["gold"])
    world = float(g["gold"][wday])
    wsrc = (g.get("sources") or {}).get("gold", "")
    feed = g.get("gulf") or {}
    shops, sdate = feed.get("r") or {}, feed.get("date")
    opts, data = [], {}
    for code, flag, en, ml, fallback, dec, gulf in CUR:
        per = inr if code == "INR" else live.get(code, fallback)
        p = shops.get(GULF.get(code))
        if p:      # Gulf: the shop rate, at the peg used on that country's page
            per, kt = fallback, _karats(p)
            local = [kt[22][0], kt[24][0]]
        elif code in GULF:
            local = None
        else:      # elsewhere: the world market price of the metal in this currency
            local = [round(world / 31.1034768 * k / 24 * per, 6) for k in (22, 24)]
        data[code] = [dec, local, list(gulf) if gulf else 0, per]
        opts.append(f'<option value="{code}" data-en="{flag} {en}" data-ml="{flag} {ml}">{flag} {en}</option>')
    wopts = "".join(f'<option value="{w}" data-en="{en}" data-ml="{ml}">{en}</option>' for w, en, ml in WEIGHTS)
    when = pg.dlabel(sdate, "en") if sdate else ""
    when_ml = pg.dlabel(sdate, "ml") if sdate else ""
    j = json.dumps({"c": data, "k": [rate, r24], "r": inr}, ensure_ascii=False, separators=(",", ":"))
    return (
        '<section class="blk fxs" aria-labelledby="fx-t">\n'
        f'<h2 id="fx-t">{bi("Gold rate in your currency", "സ്വർണവില നിങ്ങളുടെ കറൻസിയിൽ")}</h2>\n<div class="card">\n'
        '<div class="fxbar"><select id="fxsel" aria-label="Country or currency"><option value="" data-en="Choose your country" data-ml="രാജ്യം തിരഞ്ഞെടുക്കൂ">Choose your country</option>'
        f'{"".join(opts)}</select>\n<div class="fxk fxo" role="group" aria-label="Karat" hidden><button type="button" class="on" data-k="0">22K</button><button type="button" data-k="1">24K</button></div>\n'
        f'<select id="fxw" class="fxo" aria-label="Weight" hidden>{wopts}</select></div>\n'
        '<div id="fxbody" hidden>\n'
        f'<div class="fxg"><div class="fxt" id="fxshop"><span class="fxg1">{bi("Gulf shop", "ഗൾഫ് ജ്വല്ലറി")}</span><span class="fxw1" hidden>{bi("World market", "ലോകവിപണി")}</span><b id="fxs"></b><small id="fxsi"></small></div>\n'
        f'<div class="fxt"><span>{bi("Kerala", "കേരളം")}</span><b id="fxk"></b><small id="fxki"></small></div></div>\n'
        f'<p class="fxd less" id="fxdf">{bi("Difference", "വ്യത്യാസം")}: <b><span id="fxdv"></span> <span id="fxdp"></span> <span class="fxlo">{bi("less than Kerala", "കേരളത്തേക്കാൾ കുറവ്")}</span><span class="fxhi">{bi("more than Kerala", "കേരളത്തേക്കാൾ കൂടുതൽ")}</span></b></p>\n'
        f'<p class="fxn" id="fxno" hidden>{bi("No shop rate is listed for this country today.", "ഈ രാജ്യത്തെ ഇന്നത്തെ കടനിരക്ക് ലഭ്യമല്ല.")}</p>\n'
        f'<p class="fxn fxg1">{bi(f"Gulf shop rate of {when} (GoodReturns) against the Kerala board rate. Gold value only: making charge, VAT, GST and import duty are not included.", f"{when_ml}-ലെ ഗൾഫ് ജ്വല്ലറി നിരക്കും (GoodReturns) കേരള ബോർഡ് നിരക്കും. സ്വർണത്തിന്റെ വില മാത്രം: പണിക്കൂലി, വാറ്റ്, ജിഎസ്ടി, ഇറക്കുമതി തീരുവ എന്നിവ ഇല്ല.")}</p>\n'
        f'<p class="fxn fxw1" hidden>{bi(f"World gold price of {pg.dlabel(wday, 'en')} ({wsrc}), not a shop price, against the Kerala board rate. Kerala\'s rate also carries import duty and local costs.", f"{pg.dlabel(wday, 'ml')}-ലെ ലോകവിപണി വില ({wsrc}); കടയിലെ വിലയല്ല. കേരള നിരക്കിൽ ഇറക്കുമതി തീരുവയും പ്രാദേശിക ചെലവുകളും ഉൾപ്പെടുന്നു.")}</p>\n'
        f'<p class="fxn" id="fxl" hidden><a id="fxa" href="uae-gold-rate-today.html">{bi("See the <span class=fxe>UAE</span> shop rate", "<span class=fxm>യുഎഇ</span> കടകളിലെ നിരക്ക് കാണുക")}</a></p>\n'
        f'</div>\n<script type="application/json" id="fxd">{j}</script>\n<script>{JS}</script>\n'
        "</div></section>"
    )


def apply(text, rate):
    return re.sub(r"<!--FX:start-->.*?<!--FX:end-->", lambda m: f"<!--FX:start-->\n{block(rate)}\n<!--FX:end-->", text, count=1, flags=re.S)
