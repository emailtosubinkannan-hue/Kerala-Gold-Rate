#!/usr/bin/env python3
"""Static pages for search engines: a Malayalam home page and one page per big Kerala city,
in English and in Malayalam. They are rebuilt from data.json by seo.refresh(), so the rate
on every page is today's rate.

  ml/index.html                    Malayalam home page         https://<site>/ml/
  gold-rate-<city>.html            English city pages          https://<site>/gold-rate-kochi.html
  ml/gold-rate-<city>.html         Malayalam city pages

Kerala has one daily rate for the whole state, so every city page shows the same rate. Each
page earns its place by giving what a searcher in that city needs: the rate for 18K, 22K and
24K, prices for common weights with an example bill, and the last 10 days.
Malayalam text was written with automated help and is still being checked by a native reader.
"""
import html
import ratecalc as rc
import json
from datetime import datetime, timedelta, timezone

MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "ml": ["ജനു", "ഫെബ്രു", "മാർ", "ഏപ്രി", "മേയ്", "ജൂൺ", "ജൂലൈ", "ഓഗ", "സെപ്റ്റം", "ഒക്ടോ", "നവം", "ഡിസം"],
}

# slug, English, Malayalam, district English, district Malayalam, Malayalam "of/in X" (genitive), "in X" (locative)
from district_content import LOCAL, LOCAL_FACTS
import district_kms
CITIES = [
    ("kochi", "Kochi", "കൊച്ചി", "Ernakulam", "എറണാകുളം", "കൊച്ചിയിലെ", "കൊച്ചിയിൽ"),
    ("thiruvananthapuram", "Thiruvananthapuram", "തിരുവനന്തപുരം", "Thiruvananthapuram", "തിരുവനന്തപുരം", "തിരുവനന്തപുരത്തെ", "തിരുവനന്തപുരത്ത്"),
    ("kozhikode", "Kozhikode", "കോഴിക്കോട്", "Kozhikode", "കോഴിക്കോട്", "കോഴിക്കോട്ടെ", "കോഴിക്കോട്ട്"),
    ("thrissur", "Thrissur", "തൃശൂർ", "Thrissur", "തൃശൂർ", "തൃശൂരിലെ", "തൃശൂരിൽ"),
    ("kollam", "Kollam", "കൊല്ലം", "Kollam", "കൊല്ലം", "കൊല്ലത്തെ", "കൊല്ലത്ത്"),
    ("kannur", "Kannur", "കണ്ണൂർ", "Kannur", "കണ്ണൂർ", "കണ്ണൂരിലെ", "കണ്ണൂരിൽ"),
    ("palakkad", "Palakkad", "പാലക്കാട്", "Palakkad", "പാലക്കാട്", "പാലക്കാട്ടെ", "പാലക്കാട്ട്"),
    ("malappuram", "Malappuram", "മലപ്പുറം", "Malappuram", "മലപ്പുറം", "മലപ്പുറത്തെ", "മലപ്പുറത്ത്"),
    ("alappuzha", "Alappuzha", "ആലപ്പുഴ", "Alappuzha", "ആലപ്പുഴ", "ആലപ്പുഴയിലെ", "ആലപ്പുഴയിൽ"),
    ("kottayam", "Kottayam", "കോട്ടയം", "Kottayam", "കോട്ടയം", "കോട്ടയത്തെ", "കോട്ടയത്ത്"),
    ("idukki", "Idukki", "ഇടുക്കി", "Idukki", "ഇടുക്കി", "ഇടുക്കിയിലെ", "ഇടുക്കിയിൽ"),
    ("pathanamthitta", "Pathanamthitta", "പത്തനംതിട്ട", "Pathanamthitta", "പത്തനംതിട്ട", "പത്തനംതിട്ടയിലെ", "പത്തനംതിട്ടയിൽ"),
    ("wayanad", "Wayanad", "വയനാട്", "Wayanad", "വയനാട്", "വയനാട്ടിലെ", "വയനാട്ടിൽ"),
    ("kasaragod", "Kasaragod", "കാസർഗോഡ്", "Kasaragod", "കാസർഗോഡ്", "കാസർഗോഡിലെ", "കാസർഗോഡ്"),
]

# Short, safe district notes for the English city pages (what the area is, who searches it, how it relates to nearby districts).
CITY_INFO = {
    "kochi": "Kochi is the commercial capital of Kerala. Many buyers search for the Ernakulam gold rate instead; it is the same rate. Shoppers from Alappuzha, Kottayam and Idukki often compare Kochi jewellers too.",
    "thiruvananthapuram": "Thiruvananthapuram is the state capital and the district headquarters. Buyers from Kollam and Pathanamthitta often check this rate before visiting jewellers in the capital.",
    "kozhikode": "Kozhikode (Calicut) is the main city of the Malabar region. Buyers from Malappuram, Wayanad and Kannur also look at the Kozhikode rate, since it is the same rate for all of Malabar.",
    "thrissur": "Thrissur is widely known as the gold hub of Kerala, with a large number of jewellers and ornament makers. Estimates in the Wikipedia article on Thrissur's gold business put it at around 3,000 gold ornament manufacturing units, with about 40,000 artisans and others working in them. Many wedding buyers from Palakkad, Ernakulam and Malappuram shop here.",
    "kollam": "Kollam is a coastal district in the south of Kerala. Buyers here can compare the rate with Thiruvananthapuram and Alappuzha, which is the same rate; only the making charge and offers differ.",
    "kannur": "Kannur is in north Malabar. Buyers from Kasaragod and Wayanad often follow the Kannur rate, and it is the same daily Kerala rate.",
    "palakkad": "Palakkad borders Tamil Nadu. Jewellers just across the border may quote a different rate from Kerala, so use the Kerala rate shown here when you compare a Palakkad bill.",
    "malappuram": "Malappuram has many families with relatives working abroad, and wedding and festival buying is common. The daily rate is the same as in the rest of Kerala; compare making charges between shops.",
    "alappuzha": "Alappuzha is between Kochi and Kollam. Buyers here often compare Alappuzha and Kochi jewellers; both follow the same daily Kerala rate.",
    "kottayam": "Kottayam is in central Kerala. Buyers from Idukki and Pathanamthitta often shop here, and the rate is the same as in other Kerala cities.",
    "idukki": "Idukki is a hill district with fewer large jewellery shops, so many buyers also check Kottayam and Ernakulam. The rate is the same everywhere in Kerala; only making charges differ.",
    "pathanamthitta": "Pathanamthitta is in south-central Kerala. Buyers often compare shops here with Kottayam, Kollam and Thiruvananthapuram, and the daily rate is the same.",
    "wayanad": "Wayanad is a hill district in north Kerala. Many buyers also visit Kozhikode and Kannur jewellers, and the daily rate is the same across Kerala.",
    "kasaragod": "Kasaragod is the northernmost district of Kerala. Buyers close to the Karnataka border may see slightly different rates across the border, so use the Kerala rate shown here for comparison.",
}

# Nearby districts (English city pages): gives each page its own internal links and text.
NEARBY = {
    "kochi": ["alappuzha", "kottayam", "thrissur"], "thiruvananthapuram": ["kollam", "pathanamthitta", "alappuzha"],
    "kozhikode": ["malappuram", "wayanad", "kannur"], "thrissur": ["palakkad", "kochi", "malappuram"],
    "kollam": ["thiruvananthapuram", "pathanamthitta", "alappuzha"], "kannur": ["kasaragod", "wayanad", "kozhikode"],
    "palakkad": ["thrissur", "malappuram", "kochi"], "malappuram": ["kozhikode", "palakkad", "thrissur"],
    "alappuzha": ["kochi", "kottayam", "kollam"], "kottayam": ["idukki", "pathanamthitta", "alappuzha"],
    "idukki": ["kottayam", "kochi", "pathanamthitta"], "pathanamthitta": ["kollam", "kottayam", "thiruvananthapuram"],
    "wayanad": ["kozhikode", "kannur", "malappuram"], "kasaragod": ["kannur", "kozhikode", "wayanad"],
}

# English titles that also show the per-gram rate (a test against the other district pages; compare clicks in Search Console).
TITLE_TEST = {"kochi", "thiruvananthapuram", "kozhikode", "thrissur", "kannur"}

LIVE_CHART_JS = r"""
fetch(C.url+"?t="+Date.now()).then(function(r){return r.json()}).then(function(j){
var ks=Object.keys(j.days).sort(),all=[],i;for(i=0;i<ks.length;i++){var v=+j.days[ks[i]];if(v>0)all.push({t:Date.parse(ks[i]+"T00:00:00Z"),v:v})}
if(all.length<10)return;
var NS="http://www.w3.org/2000/svg",W=640,H=320,PR=84,PT=14,PB=30,PL=8,DAY=864e5,RG=[7,30,90,180,365,0],cur=1,pts=[],sel=0;
var nf=new Intl.NumberFormat("en-IN",{maximumFractionDigits:0});function f(v){return"₹"+nf.format(Math.round(v))}
function fd(t,y){return new Date(t).toLocaleDateString(C.loc,{day:"numeric",month:"short",year:y?"numeric":undefined,timeZone:"UTC"})}
function fm(t){return new Date(t).toLocaleDateString(C.loc,{month:"short",year:"2-digit",timeZone:"UTC"})}
box.innerHTML='<div class="lc-sum" id="lc-sum"></div><div class="lc-tabs" role="group"></div><div class="lc-wrap"><svg id="lc-svg" viewBox="0 0 '+W+' '+H+'" role="img" tabindex="0"></svg><div class="lc-tip" id="lc-tip" hidden></div></div>';
var tabs=box.querySelector(".lc-tabs"),svg=box.querySelector("#lc-svg"),tip=box.querySelector("#lc-tip"),sum=box.querySelector("#lc-sum");
C.tabs.forEach(function(n,k){var b=document.createElement("button");b.type="button";b.textContent=n;b.onclick=function(){cur=k;draw(true)};tabs.appendChild(b)});
function el(n,a){var e=document.createElementNS(NS,n),k;for(k in a)e.setAttribute(k,a[k]);return e}
function nice(lo,hi){var raw=(hi-lo)/4||1,m=Math.pow(10,Math.floor(Math.log(raw)/Math.LN10)),r=raw/m,s=(r<1.5?1:r<3?2:r<7?5:10)*m,a=Math.floor(lo/s)*s,b=Math.ceil(hi/s)*s,t=[],x;for(x=a;x<=b+1e-6;x+=s)t.push(x);return t}
var X,Y,lo,hi,t0,t1;
function draw(anim){
 var last=all[all.length-1],d=RG[cur],cut=d?last.t-d*DAY:0,k;pts=all.filter(function(p){return p.t>=cut});if(pts.length<2)pts=all.slice(-2);
 var mn=Infinity,mx=-Infinity;pts.forEach(function(p){if(p.v<mn)mn=p.v;if(p.v>mx)mx=p.v});
 var tk=nice(mn,mx);lo=tk[0];hi=tk[tk.length-1];t0=pts[0].t;t1=pts[pts.length-1].t;
 X=function(t){return PL+(t-t0)/((t1-t0)||1)*(W-PL-PR)};Y=function(v){return PT+(hi-v)/((hi-lo)||1)*(H-PT-PB)};
 svg.textContent="";
 var df=el("defs",{}),g=el("linearGradient",{id:"lcg",x1:0,y1:0,x2:0,y2:1});g.appendChild(el("stop",{offset:"0%","stop-color":"var(--lc)","stop-opacity":".42"}));g.appendChild(el("stop",{offset:"100%","stop-color":"var(--lc)","stop-opacity":"0"}));df.appendChild(g);svg.appendChild(df);
 tk.forEach(function(v){var y=Y(v);svg.appendChild(el("line",{x1:PL,x2:W-PR+6,y1:y,y2:y,class:"lc-g"}));var tx=el("text",{x:W-2,y:y+5,"text-anchor":"end",class:"lc-t"});tx.textContent=f(v);svg.appendChild(tx)});
 var n=4,i,seen={};for(i=0;i<=n;i++){var tt=t0+(t1-t0)*i/n,lb=d&&d<=40?fd(tt):fm(tt);if(seen[lb])continue;seen[lb]=1;var x=X(tt),a=i===0?"start":i===n?"end":"middle",tx2=el("text",{x:x,y:H-8,"text-anchor":a,class:"lc-t"});tx2.textContent=lb;svg.appendChild(tx2)}
 var ln=pts.map(function(p){return X(p.t).toFixed(1)+","+Y(p.v).toFixed(1)}).join(" ");
 svg.appendChild(el("polygon",{points:X(t0).toFixed(1)+","+(H-PB)+" "+ln+" "+X(t1).toFixed(1)+","+(H-PB),fill:"url(#lcg)",class:anim?"lc-ar lc-an":"lc-ar"}));
 svg.appendChild(el("polyline",{points:ln,class:anim?"lc-ln lc-an":"lc-ln",pathLength:1}));
 svg.appendChild(el("line",{id:"lc-v",y1:PT,y2:H-PB,class:"lc-cv"}));svg.appendChild(el("circle",{id:"lc-c",r:6,class:"lc-dot"}));
 var bs=tabs.children;for(k=0;k<bs.length;k++)bs[k].setAttribute("aria-pressed",String(k===cur));
 var a0=pts[0].v,a1=pts[pts.length-1].v,df2=a1-a0,pc=a0?df2/a0*100:0;
 sum.className="lc-sum "+(df2>0?"lc-up":df2<0?"lc-dn":"");var chg=(df2>0?"▲ +":df2<0?"▼ −":"")+f(Math.abs(df2))+" ("+Math.abs(pc).toFixed(1)+"%)",rng=fd(t0,1)+" – "+fd(t1,1);sum.innerHTML="<b></b><small></small>";sum.firstChild.textContent=chg;sum.lastChild.textContent=rng;
 svg.setAttribute("aria-label",C.lbl+" "+chg+", "+rng);
 show(pts.length-1,false)}
function show(i,tipOn){sel=i;var p=pts[i],x=X(p.t),y=Y(p.v),c=svg.querySelector("#lc-c"),v=svg.querySelector("#lc-v");c.setAttribute("cx",x);c.setAttribute("cy",y);v.setAttribute("x1",x);v.setAttribute("x2",x);
 tip.hidden=false;tip.innerHTML='<b>'+fd(p.t,1)+'</b><span>'+C.k22+': <i>'+f(p.v)+'</i></span><span>'+C.k24+': <i>'+f(p.v*24/22)+'</i></span><span>'+C.pav+': <i>'+f(p.v*8)+'</i></span>';
 var wr=svg.parentNode,sx=wr.clientWidth/W,sy=wr.clientHeight/H,px=x*sx,py=y*sy,th=tip.offsetHeight;
 if(px<wr.clientWidth/2){tip.style.left=(px+16)+"px";tip.style.transform="none"}else{tip.style.left=(px-16)+"px";tip.style.transform="translateX(-100%)"}
 tip.style.top=Math.min(Math.max(py-th/2,0),Math.max(0,wr.clientHeight-th))+"px";v.style.opacity=tipOn?1:.45}
function at(ev){var r=svg.getBoundingClientRect(),x=(ev.clientX-r.left)/r.width*W,best=0,bd=1e9,i;for(i=0;i<pts.length;i++){var dd=Math.abs(X(pts[i].t)-x);if(dd<bd){bd=dd;best=i}}show(best,true)}
svg.addEventListener("pointermove",at);svg.addEventListener("pointerdown",at);svg.addEventListener("pointerleave",function(){show(pts.length-1,false)});
svg.addEventListener("keydown",function(ev){if(ev.key==="ArrowLeft"){show(Math.max(0,sel-1),true);ev.preventDefault()}else if(ev.key==="ArrowRight"){show(Math.min(pts.length-1,sel+1),true);ev.preventDefault()}});
draw(false)}).catch(function(){});
"""

WEIGHTS = [(1, ""), (2, ""), (4, ""), (8, "p1"), (10, ""), (16, "p2"), (24, "p3"), (40, "p5")]
KARATS = [22, 24, 18]
MAKING = 0.10   # example making charge
GST = 0.03


def _cbi(en, ml):
    return f'<span class="bi"><span class="s-en">{en}</span><span class="s-ml" lang="ml">{ml}</span></span>'


def inr(n):
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def esc(s):
    return html.escape(s, quote=True)


def long_ml(date):
    """2026 ഡിസംബർ 24: the full Malayalam date, for running sentences."""
    import month_ml_gen   # imported here: month_ml_gen imports this module
    y, m, d = date.split("-")
    return f"{y} {month_ml_gen.MONTHS_ML[int(m) - 1]} {int(d)}"


def dlabel(date, lang):
    y, m, d = date.split("-")
    return f"{int(d)} {MONTHS[lang][int(m) - 1]} {y}"


IST_TZ = timezone(timedelta(hours=5, minutes=30))
STAMP_LABEL = {"en": "Last updated", "ml": "അവസാനം പുതുക്കിയത്"}
SRC_LABEL = {"en": "Source", "ml": "സ്രോതസ്സ്"}
SRC_NAME = {"en": "All Kerala Gold & Silver Merchants Association (AKGSMA)",
            "ml": "ഓൾ കേരള ഗോൾഡ് ആൻഡ് സിൽവർ മർച്ചന്റ്സ് അസോസിയേഷൻ (AKGSMA)"}
BASED_ON = {"@type": "WebPage", "name": "AKGSMA daily gold rate", "url": "https://akgsma.com/",
            "publisher": {"@type": "Organization", "name": "All Kerala Gold & Silver Merchants Association",
                          "alternateName": "AKGSMA", "url": "https://akgsma.com/"}}


def stamp_html(updated, lang="en", short=False):
    """Visible, crawlable 'Last updated' line with a machine-readable <time> (Indian Standard Time)."""
    try:
        dt = datetime.fromisoformat(updated).astimezone(IST_TZ)
    except Exception:
        return ""
    h = dt.hour % 12 or 12
    text = f"{dlabel(dt.strftime('%Y-%m-%d'), lang)}, {h}:{dt.minute:02d} {'AM' if dt.hour < 12 else 'PM'} IST"
    return (f'<p class="stamp" id="stamp">{STAMP_LABEL[lang]}: '
            f'<time datetime="{dt.isoformat(timespec="minutes")}">{text}</time></p>')


SRC_STAMP = {
    "en": dict(k="Kerala rate (AKGSMA board rate)", g="Gulf shop rate", f="Exchange rate", u="per US dollar, European Central Bank", fresh="Prices are not from the same moment: each source has its own date."),
    "ml": dict(k="കേരള നിരക്ക് (AKGSMA ബോർഡ് നിരക്ക്)", g="ഗൾഫ് ഷോപ്പ് നിരക്ക്", f="വിനിമയ നിരക്ക്", u="ഒരു യുഎസ് ഡോളറിന്, യൂറോപ്യൻ സെൻട്രൽ ബാങ്ക്", fresh="ഓരോ സ്രോതസ്സിനും വ്യത്യസ്ത തീയതിയാണ്, എല്ലാം ഒരേ നിമിഷത്തെ വിലയല്ല."),
}


def stamp_gulf_html(updated, lang, gdate, gsrc, fk, usd):
    """Three separate dates for pages that combine sources: Kerala rate time, Gulf quote date, FX date.
    The Kerala line is the rate's own time (not the page build time)."""
    try:
        dt = datetime.fromisoformat(updated).astimezone(IST_TZ)
    except Exception:
        return ""
    t = SRC_STAMP[lang]
    h = dt.hour % 12 or 12
    ktext = f"{dlabel(dt.strftime('%Y-%m-%d'), lang)}, {h}:{dt.minute:02d} {'AM' if dt.hour < 12 else 'PM'} IST"
    gtext = dlabel(gdate, lang) if gdate else ("തീയതി ലഭ്യമല്ല" if lang == "ml" else "date not available")
    gs = f" ({gsrc})" if gsrc else ""
    return (f'<p class="stamp" id="stamp">{t["k"]}: <time datetime="{dt.isoformat(timespec="minutes")}">{ktext}</time></p>'
            f'<p class="stamp small">{t["g"]}: {gtext}{gs} · {t["f"]}: ₹{usd:.2f} {t["u"]}, {dlabel(fk, lang)}</p>')


def bill(rate, grams):
    """Gold value and an example bill with 10% making charge and 3% GST."""
    gold = rate * grams
    return gold, gold * (1 + MAKING) * (1 + GST)



MONTHS_LONG_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MIN_MONTH_PAGE_DAYS = 7   # same rule as month_gen: a month page exists when this many days are saved


def city_extras(lang, city, cname, rate, date, ds, pre):
    """Text sections for a district page, built from the saved daily rates: a month-by-month table,
    what moves the rate (with the last 30 days in numbers), and four buyer questions.
    Returns (month_html, drivers_html, extra_faqs)."""
    ml = lang == "ml"
    g = inr(rate)
    upto = [(d_, v) for d_, v in ds if d_ <= date]
    # ---- month by month (last 6 months that have at least 3 saved days)
    groups = {}
    for d_, v in upto:
        groups.setdefault(d_[:7], []).append((d_, v))
    full = {ym for ym, lst in groups.items() if len(lst) >= MIN_MONTH_PAGE_DAYS}
    yms = [ym for ym in sorted(groups) if len(groups[ym]) >= 3][-6:][::-1]
    rows = ""
    for ym in yms:
        lst = groups[ym]
        lo, hi = min(v for _, v in lst), max(v for _, v in lst)
        df = lst[-1][1] - lst[0][1]
        pc = df / lst[0][1] * 100 if lst[0][1] else 0
        chg = "–" if df == 0 else ("▲ +" if df > 0 else "▼ −") + "₹" + inr(abs(df) * 8) + f"<br><small>{abs(pc):.1f}%</small>"
        y, m = ym.split("-")
        if ml:
            label = f"{MONTHS['ml'][int(m) - 1]} {y}"
        else:
            label = f"{MONTHS['en'][int(m) - 1]} {y}"
            if ym in full:
                label = f'<a href="gold-rate-kerala-{MONTHS_LONG_EN[int(m) - 1].lower()}-{y}.html" title="{MONTHS_LONG_EN[int(m) - 1]} {y} gold rate in Kerala">{label}</a>'
        rows += f"<tr><td>{label}</td><td>₹{inr(lo * 8)}</td><td>₹{inr(hi * 8)}</td><td>{chg}</td></tr>"
    month_html = ""
    if not ml:
        links = [f'<a href="gold-rate-kerala-{MONTHS_LONG_EN[int(ym[5:7]) - 1].lower()}-{ym[:4]}.html">{MONTHS["en"][int(ym[5:7]) - 1]} {ym[:4]}</a>' for ym in yms if ym in full][:4]
        if links:
            month_html = f'<p class="small">Daily Kerala rates by month: {" · ".join(links)}.</p>'
    else:
        import month_ml_gen
        links = [f'<a href="gold-rate-kerala-{MONTHS_LONG_EN[int(ym[5:7]) - 1].lower()}-{ym[:4]}.html">{month_ml_gen.name(ym)}</a>' for ym in yms if ym in full][:4]
        if links:
            month_html = f'<p class="small">മാസംതോറുമുള്ള കേരള സ്വർണവില: {" · ".join(links)}.</p>'
    # ---- what moves the rate, with the last 30 saved days in numbers
    recent = upto[-30:]
    drivers_html = ""
    moves = [(recent[i][0], recent[i][1] - recent[i - 1][1]) for i in range(1, len(recent))]
    if len(recent) >= 10 and moves:
        n = len(recent)
        k = sum(1 for _, d_ in moves if d_ != 0)
        bd, bv = max(moves, key=lambda x: abs(x[1]))
        avg = sum(v for _, v in recent) / n
        pct = abs(rate - avg) / avg * 100
        if ml:
            move_p = (f"അടുത്തിടെയുള്ള ചലനം: രേഖപ്പെടുത്തിയ കഴിഞ്ഞ {n} ദിവസത്തിൽ {k} ദിവസം വില മാറി. "
                      + (f"ഒറ്റദിവസത്തെ ഏറ്റവും വലിയ മാറ്റം {dlabel(bd, lang)}-ന് ഗ്രാമിന് ₹{inr(abs(bv))} (പവന് ₹{inr(abs(bv) * 8)}) {'കൂടിയതാണ്' if bv > 0 else 'കുറഞ്ഞതാണ്'}. " if bv else "")
                      + f"ഇന്നത്തെ ഗ്രാമിന് ₹{g} എന്ന വില {n} ദിവസത്തെ ശരാശരിയായ ₹{inr(avg)}-നേക്കാൾ {pct:.1f}% {'കൂടുതലാണ്' if rate > avg else 'കുറവാണ്' if rate < avg else 'തുല്യമാണ്'}.")
            drivers_html = (
                f"<h2>{city[5]} സ്വർണവിലയെ സ്വാധീനിക്കുന്നത് എന്തെല്ലാം</h2>"
                f"<p>കേരളത്തിൽ എല്ലായിടത്തും AKGSMA പ്രഖ്യാപിക്കുന്ന ഒരേ ദിവസ നിരക്കാണ്; {city[6]} ഇതുതന്നെയാണ് നിരക്ക്. ആ നിരക്ക് അന്താരാഷ്ട്ര സ്വർണവില, ഡോളർ–രൂപ നിരക്ക്, ഇറക്കുമതി തീരുവ, പ്രാദേശിക ആവശ്യം എന്നിവയെ പിന്തുടരുന്നു.</p>"
                f"<p>{esc(move_p)}</p>"
                f'<p class="small"><a href="{pre}gold-guides.html">കേരള സ്വർണം വാങ്ങൽ ഗൈഡുകൾ</a> (English)</p>')
        else:
            drivers_html = (
                f"<h2>What moves the gold rate in {esc(cname)}</h2>"
                f"<p>{esc(cname)} has no gold rate of its own. It follows the daily AKGSMA rate for Kerala, and that rate follows the world gold price, the dollar-rupee rate, import duty and local demand. The guides explain each one.</p>"
                f"<p>Recent movement: in the last {n} saved days the rate changed on {k} days. "
                + (f"The biggest one-day move was ₹{inr(abs(bv))} per gram (₹{inr(abs(bv) * 8)} per pavan) {'up' if bv > 0 else 'down'} on {dlabel(bd, lang)}. " if bv else "")
                + f"Today’s ₹{g} per gram is {pct:.1f}% {'above' if rate > avg else 'below' if rate < avg else 'equal to'} the {n}-day average of ₹{inr(avg)}.</p>"
                f'<p class="small">Planning a purchase? See the <a href="{pre}gold-guides.html">Kerala gold buying guides</a>.</p>')
    # ---- buyer questions (these also go into the FAQ structured data)
    one_pct = inr(rate * 8 * 0.01)
    if ml:
        faqs = [
            (f"{city[6]} ജ്വല്ലറികൾ സാധാരണ എത്ര പണിക്കൂലി ഈടാക്കും?",
             f"കടയും ഡിസൈനും അനുസരിച്ച് മാറും. സാധാരണ ചെയിനുകൾക്കും നാണയങ്ങൾക്കും പണിക്കൂലി കുറവായിരിക്കും; ടെമ്പിൾ, ആന്റിക്, വിവാഹ ആഭരണങ്ങൾക്ക് കൂടുതലും. സ്വർണത്തിന്റെ വിലയുടെ ശതമാനമായാണ് പല കടകളും പറയുക; ശതമാനം എഴുതി വാങ്ങി രണ്ടോ മൂന്നോ കടകളിൽ താരതമ്യം ചെയ്യുക. ഇന്നത്തെ നിരക്കിൽ ഒരു പവന് ഓരോ 1% പണിക്കൂലിയും ഏകദേശം ₹{one_pct} ആണ്."),
            (f"{city[6]} വാങ്ങുന്ന സ്വർണത്തിന്റെ പരിശുദ്ധി എങ്ങനെ പരിശോധിക്കാം?",
             "ഓരോ ആഭരണത്തിലും BIS ഹാൾമാർക്ക് നോക്കുക. BIS ലോഗോ, പരിശുദ്ധി (22K916 എന്നാൽ 22 കാരറ്റ്, 91.6% സ്വർണം), 6 അക്ഷരങ്ങളുള്ള HUID കോഡ് എന്നിവ ഉണ്ടാകും. BIS Care ആപ്പിൽ HUID പരിശോധിക്കാം. തൂക്കം, പരിശുദ്ധി, നിരക്ക്, പണിക്കൂലി എന്നിവ രേഖപ്പെടുത്തിയ ബിൽ സൂക്ഷിക്കുക."),
            (f"{city[6]} പഴയ സ്വർണത്തിന് എത്ര വില കിട്ടും?",
             f"പഴയ സ്വർണത്തിന് ജ്വല്ലറികൾ സാധാരണ അന്നത്തെ നിരക്കിനേക്കാൾ കുറവാണ് നൽകുക; പരിശുദ്ധി പരിശോധിക്കുകയും ഉരുക്കുമ്പോഴുള്ള നഷ്ടം കണക്കാക്കുകയും ചെയ്യും. ഇന്ന് 22K-ക്ക് ഗ്രാമിന് ₹{g} ആണ് അടിസ്ഥാന നിരക്ക്. പരിശോധനാഫലം ചോദിക്കുക, രണ്ട് കടകളിലെ വാഗ്ദാനം താരതമ്യം ചെയ്യുക, മാറ്റി വാങ്ങുമ്പോൾ ആ തുക പുതിയ ബില്ലിൽ നിന്ന് കുറയ്ക്കുന്നുണ്ടോ എന്ന് ഉറപ്പാക്കുക."),
            (f"{city[6]} സ്വർണവില എപ്പോഴാണ് മാറുന്നത്?",
             f"കേരളത്തിലെ നിരക്ക് സാധാരണ രാവിലെ ഏകദേശം 9:30 മുതൽ 10:30 വരെ AKGSMA പ്രഖ്യാപിക്കും; ചില ദിവസങ്ങളിൽ പിന്നീട് വീണ്ടും മാറ്റും. എല്ലാ ജില്ലകളിലും ഒരേ നിരക്കായതിനാൽ കേരളത്തിലെ നിരക്ക് മാറുമ്പോൾ {city[5]} നിരക്കും മാറും. ഈ പേജ് ദിവസവും പല തവണ പുതിയ നിരക്ക് പരിശോധിക്കുന്നു."),
        ]
    else:
        faqs = [
            (f"What making charge do jewellers in {cname} usually take?",
             f"It differs by shop and by design. Plain chains and coins usually carry a lower making charge, and detailed temple, antique or bridal jewellery carries more. Many shops quote it as a percentage of the gold value, so ask for the percentage in writing and compare two or three shops. At today’s rate, each 1% of making charge on one pavan is about ₹{one_pct}."),
            (f"How can I check the purity of gold bought in {cname}?",
             "Look for the BIS hallmark on each piece. It shows the BIS logo, the purity (22K916 means 22 carat, 91.6% gold) and a 6-character HUID code. You can verify the HUID in the BIS Care app. Keep the bill, which should list the weight, purity, rate and making charge."),
            (f"What price will I get for old gold in {cname}?",
             f"Jewellers usually pay less than the day’s rate for old gold, because they test the purity and allow for melting loss. The 22K reference rate today is ₹{g} per gram. Ask for the test result, compare offers from two shops, and check that the exchange value is taken off the new bill."),
            (f"When does the gold rate change in {cname}?",
             f"The Kerala rate is usually announced by AKGSMA in the morning, around 9:30 to 10:30, and on some days it is revised again later. The same rate applies in all districts, so the {cname} rate changes when the Kerala rate changes. This page checks for a new rate several times a day."),
        ]
    return month_html, drivers_html, faqs


# ---------------------------------------------------------------- text
TX = {
    "en": {
        "lang": "en-IN", "locale": "en_IN",
        "nav": ["Home", "About", "Contact", "Privacy"],
        "other": "മലയാളം", "brand": "Kerala Gold Rate",
        "home_h1": "Kerala Gold Rate Today",
        "city_h1": "Gold Rate in {c} Today",
        "home_title": "Kerala Gold Rate Today: 1 Pavan ₹{p} | 22K ₹{g}/g",
        "city_title": "Gold Rate in {c} Today: 22 Carat ₹{g}/g | 24K, 18K",
        "home_desc": "1 pavan gold rate in Kerala today ({d}): ₹{p}. 22K ₹{g}/g, 24K ₹{g24}, 18K ₹{g18}. Updated daily around 10 am.",
        "city_desc": "{c} gold rate today ({d}): 22 carat ₹{g}/g, 24 carat ₹{g24}, 18 carat ₹{g18}. Price by weight, 10-day history and a jewellery price calculator.",
        "lead": "{where} gold rate on {d}: 22K gold is ₹{g} per gram and ₹{p} per pavan (8 g).",
        "where_home": "Kerala", "where_city": "{c}",
        "per_g": "per gram", "per_p": "per pavan (8 g)",
        "up": "Up ₹{n} per gram since {d}.", "down": "Down ₹{n} per gram since {d}.", "same": "Unchanged since {d}.",
        "h_pur": "Rate by purity", "pur_cols": ["Purity", "Per gram", "Per pavan (8 g)"],
        "pur_note": "22K is what Kerala jewellers use for ornaments. 24K is almost pure gold (coins and bars). 18K is used for jewellery set with stones.",
        "h_wt": "22K gold price for common weights",
        "wt_cols": ["Weight", "Gold value", "Example bill*"],
        "wt_lbl": {"": "{n} g", "p1": "8 g (1 pavan)", "p2": "16 g (2 pavan)", "p3": "24 g (3 pavan)", "p5": "40 g (5 pavan)"},
        "wt_note": "*Example only: gold value plus a 10% making charge, then 3% GST on both. Real making charges depend on the design and the shop, and a small hallmarking fee is extra.",
        "h_hist": "Last 10 days", "hist_cols": ["Date", "22K per gram", "Change"],
        "h_note": "About this rate",
        "city_note": "{c} is in {dist} district and follows the single daily rate announced by AKGSMA for all of Kerala. Compare the making charge and the final bill, not only the rate.",
        "home_note": "Most jewellers in Kerala follow the one daily rate announced by the All Kerala Gold & Silver Merchants Association (AKGSMA), so the rate is usually the same across the state. What differs from shop to shop is the making charge, discounts and offers, so compare the final bill and not only the rate.",
        "src": "The 22K and 18K rates are the official AKGSMA board rates; 24K is calculated from 22K. Rates are indicative. See <a href=\"{p}about.html#sources\">data sources</a>.",
        "cta": "Open the full Kerala gold rate page",
        "cta_sub": "Charts, buying guide, international gold, Gulf rates and a price calculator.",
        "h_faq": "Questions",
        "faq_city": [
            ("What is the gold rate in {c} today?",
             "On {d}, 22K gold in {c} is ₹{g} per gram and ₹{p} per pavan (8 g). 24K is ₹{g24} per gram and 18K is ₹{g18} per gram."),
            ("Is the gold rate in {c} different from other Kerala cities?",
             "Usually not. Kerala jewellers mostly follow one daily rate announced by the All Kerala Gold & Silver Merchants Association (AKGSMA). Making charges, discounts and offers are what change from shop to shop."),
            ("How much does one pavan of gold cost in {c}?",
             "One pavan is 8 grams. At today’s rate the gold alone costs ₹{p}. With a 10% making charge and 3% GST the example bill is about ₹{pb}. Your jeweller’s making charge decides the real amount."),
            ("Why is the jeweller’s bill higher than the gold rate?",
             "The rate is the price of the gold only. The bill adds making charges, 3% GST on the gold and making charges, and a small hallmarking fee."),
        ],
        "faq_home": [
            ("What is the gold rate in Kerala today?",
             "On {d}, 22K gold in Kerala is ₹{g} per gram and ₹{p} per pavan (8 g). 24K is ₹{g24} per gram and 18K is ₹{g18} per gram."),
            ("How many grams are in one pavan?",
             "One pavan is 8 grams. Multiply the per-gram rate by 8 to get the price of one pavan."),
            ("Is the gold rate the same in every Kerala city?",
             "Usually yes. Kerala jewellers mostly follow one daily rate announced by the All Kerala Gold & Silver Merchants Association (AKGSMA). Making charges and discounts differ from shop to shop."),
            ("Why is the jeweller’s bill higher than the gold rate?",
             "The rate is the price of the gold only. The bill adds making charges, 3% GST on the gold and making charges, and a small hallmarking fee."),
        ],
        "h_cities": "Gold rate in other Kerala cities",
        "foot": "Kerala Gold Rate is an independent, free site with no ads. Rates are indicative: your jeweller’s final price can differ, and making charges, GST and hallmarking are extra. Not financial advice.",
        "bc_home": "Kerala Gold Rate",
    },
    "ml": {
        "lang": "ml-IN", "locale": "ml_IN",
        "nav": ["ഹോം", "ഞങ്ങളെക്കുറിച്ച്", "ബന്ധപ്പെടുക", "സ്വകാര്യത"],
        "other": "English", "brand": "കേരള സ്വർണവില",
        "home_h1": "ഇന്നത്തെ കേരള സ്വർണവില",
        "city_h1": "{cl} ഇന്നത്തെ സ്വർണവില",
        "home_title": "ഇന്നത്തെ സ്വർണവില കേരളം: 1 പവന് ₹{p} | 22K ₹{g}",
        "city_title": "{c} ഇന്നത്തെ സ്വർണവില: 1 പവന് ₹{p} | 22K ₹{g}",
        "home_desc": "ഇന്നത്തെ കേരള സ്വർണവില ({d}): 1 പവൻ ₹{p}, 22K ഗ്രാമിന് ₹{g}; 24K ₹{g24}, 18K ₹{g18}. എല്ലാ ദിവസവും രാവിലെ 10 മണിയോടെ പുതുക്കും.",
        "city_desc": "{c} ഇന്നത്തെ സ്വർണവില ({d}): 1 പവൻ ₹{p}, 22K ഗ്രാമിന് ₹{g}; 24K ₹{g24}, 18K ₹{g18}. എല്ലാ ദിവസവും രാവിലെ 10 മണിയോടെ പുതുക്കും.",
        "lead": "{d}-ലെ {where} സ്വർണവില: 22K സ്വർണത്തിന് ഗ്രാമിന് ₹{g}, പവന് (8 ഗ്രാം) ₹{p}.",
        "where_home": "കേരളത്തിലെ", "where_city": "{cl}",
        "per_g": "ഗ്രാമിന്", "per_p": "പവന് (8 ഗ്രാം)",
        "up": "{d}-നെ അപേക്ഷിച്ച് ഗ്രാമിന് ₹{n} വർധിച്ചു.", "down": "{d}-നെ അപേക്ഷിച്ച് ഗ്രാമിന് ₹{n} കുറഞ്ഞു.", "same": "{d}-നെ അപേക്ഷിച്ച് മാറ്റമില്ല.",
        "h_pur": "കാരറ്റ് അനുസരിച്ചുള്ള സ്വർണവില", "pur_cols": ["പരിശുദ്ധി", "ഗ്രാമിന്", "പവന് (8 ഗ്രാം)"],
        "pur_note": "ആഭരണങ്ങൾക്ക് കേരളത്തിലെ ജ്വല്ലറികൾ 22K ആണ് ഉപയോഗിക്കുന്നത്. 24K ഏതാണ്ട് ശുദ്ധ സ്വർണമാണ് (നാണയങ്ങളും ബാറുകളും). കല്ലുകൾ പതിച്ച ആഭരണങ്ങൾക്ക് 18K ഉപയോഗിക്കുന്നു.",
        "h_wt": "വിവിധ തൂക്കത്തിലെ 22K സ്വർണവില",
        "wt_cols": ["തൂക്കം", "സ്വർണത്തിന്റെ വില", "ഉദാഹരണ ബിൽ*"],
        "wt_lbl": {"": "{n} ഗ്രാം", "p1": "8 ഗ്രാം (1 പവൻ)", "p2": "16 ഗ്രാം (2 പവൻ)", "p3": "24 ഗ്രാം (3 പവൻ)", "p5": "40 ഗ്രാം (5 പവൻ)"},
        "wt_note": "*ഉദാഹരണം മാത്രം: സ്വർണത്തിന്റെ വിലയും 10% പണിക്കൂലിയും കൂട്ടി, രണ്ടിനും 3% ജിഎസ്ടി ചേർത്തത്. യഥാർത്ഥ പണിക്കൂലി ഡിസൈനും കടയും അനുസരിച്ച് മാറും; ഹാൾമാർക്കിങ് ഫീസ് വേറെ.",
        "h_hist": "കഴിഞ്ഞ 10 ദിവസത്തെ വില", "hist_cols": ["തീയതി", "22K ഗ്രാമിന്", "മാറ്റം"],
        "h_note": "ഈ നിരക്കിനെക്കുറിച്ച്",
        "city_note": "{c} {dist} ജില്ലയിലാണ്, കേരളമൊട്ടാകെ AKGSMA പ്രഖ്യാപിക്കുന്ന ഒരേ ദിവസത്തെ സ്വർണവിലയാണ് ഇവിടെയും ബാധകമാകുന്നത്. വില മാത്രമല്ല, പണിക്കൂലിയും അന്തിമ ബില്ലും താരതമ്യം ചെയ്യുക.",
        "home_note": "കേരളത്തിലെ മിക്ക ജ്വല്ലറികളും ഓൾ കേരള ഗോൾഡ് ആൻഡ് സിൽവർ മർച്ചന്റ്സ് അസോസിയേഷൻ (AKGSMA) പ്രഖ്യാപിക്കുന്ന ഒരേ ദിവസ വിലയാണ് പിന്തുടരുന്നത്, അതിനാൽ സാധാരണയായി സംസ്ഥാനത്ത് എല്ലായിടത്തും വില ഒന്നുതന്നെയാണ്. കടകൾ തമ്മിൽ വ്യത്യാസം വരുന്നത് പണിക്കൂലി, ഡിസ്കൗണ്ട്, ഓഫറുകൾ എന്നിവയിലാണ്; അതിനാൽ വില മാത്രമല്ല, അന്തിമ ബില്ലും താരതമ്യം ചെയ്യുക.",
        "src": "22K, 18K നിരക്കുകൾ AKGSMA ബോർഡിന്റെ ഔദ്യോഗിക നിരക്കുകളാണ്; 24K 22K-ൽ നിന്ന് കണക്കാക്കുന്നു. ഇത് ഏകദേശ വിലയാണ്. <a href=\"{p}about.html#sources\">ഡാറ്റ സ്രോതസ്സുകൾ</a> കാണുക.",
        "cta": "പൂർണ്ണ കേരള സ്വർണവില പേജ് തുറക്കുക",
        "cta_sub": "ചാർട്ടുകൾ, വാങ്ങൽ ഗൈഡ്, അന്താരാഷ്ട്ര സ്വർണവില, ഗൾഫ് വിലകൾ, വില കണക്കാക്കുന്ന കാൽക്കുലേറ്റർ.",
        "h_faq": "സംശയങ്ങൾ",
        "faq_city": [
            ("{cl} ഇന്നത്തെ സ്വർണവില എത്രയാണ്?",
             "{d}-ന് {cn} 22K സ്വർണത്തിന് ഗ്രാമിന് ₹{g}, പവന് (8 ഗ്രാം) ₹{p}. 24K ഗ്രാമിന് ₹{g24}, 18K ഗ്രാമിന് ₹{g18}."),
            ("{cl} സ്വർണവില കേരളത്തിലെ മറ്റ് നഗരങ്ങളിലേതിൽ നിന്ന് വ്യത്യസ്തമാണോ?",
             "സാധാരണയായി അല്ല. കേരളത്തിലെ ജ്വല്ലറികൾ മിക്കവാറും ഓൾ കേരള ഗോൾഡ് ആൻഡ് സിൽവർ മർച്ചന്റ്സ് അസോസിയേഷൻ (AKGSMA) പ്രഖ്യാപിക്കുന്ന ഒരേ ദിവസ വിലയാണ് പിന്തുടരുന്നത്. കടകൾ തമ്മിൽ മാറുന്നത് പണിക്കൂലി, ഡിസ്കൗണ്ട്, ഓഫറുകൾ എന്നിവയാണ്."),
            ("{cn} ഒരു പവൻ സ്വർണത്തിന് എത്ര രൂപയാകും?",
             "ഒരു പവൻ 8 ഗ്രാമാണ്. ഇന്നത്തെ വിലയിൽ സ്വർണത്തിന് മാത്രം ₹{p}. 10% പണിക്കൂലിയും 3% ജിഎസ്ടിയും ചേർത്താൽ ഉദാഹരണ ബിൽ ഏകദേശം ₹{pb}. യഥാർത്ഥ തുക ജ്വല്ലറിയുടെ പണിക്കൂലി അനുസരിച്ചിരിക്കും."),
            ("സ്വർണവിലയെക്കാൾ ജ്വല്ലറി ബിൽ കൂടുതലാകുന്നത് എന്തുകൊണ്ട്?",
             "വില സ്വർണത്തിന്റേത് മാത്രമാണ്. ബില്ലിൽ പണിക്കൂലി, സ്വർണത്തിനും പണിക്കൂലിക്കും 3% ജിഎസ്ടി, ചെറിയ ഹാൾമാർക്കിങ് ഫീസ് എന്നിവ ചേരുന്നു."),
        ],
        "faq_home": [
            ("ഇന്നത്തെ കേരള സ്വർണവില എത്രയാണ്?",
             "{d}-ന് കേരളത്തിൽ 22K സ്വർണത്തിന് ഗ്രാമിന് ₹{g}, പവന് (8 ഗ്രാം) ₹{p}. 24K ഗ്രാമിന് ₹{g24}, 18K ഗ്രാമിന് ₹{g18}."),
            ("ഒരു പവൻ എത്ര ഗ്രാമാണ്?",
             "ഒരു പവൻ 8 ഗ്രാമാണ്. ഒരു പവന്റെ വില കിട്ടാൻ ഗ്രാം വിലയെ 8 കൊണ്ട് ഗുണിക്കുക."),
            ("കേരളത്തിലെ എല്ലാ നഗരങ്ങളിലും സ്വർണവില ഒന്നുതന്നെയാണോ?",
             "സാധാരണയായി അതെ. കേരളത്തിലെ ജ്വല്ലറികൾ മിക്കവാറും ഓൾ കേരള ഗോൾഡ് ആൻഡ് സിൽവർ മർച്ചന്റ്സ് അസോസിയേഷൻ (AKGSMA) പ്രഖ്യാപിക്കുന്ന ഒരേ ദിവസ വിലയാണ് പിന്തുടരുന്നത്. പണിക്കൂലിയും ഡിസ്കൗണ്ടും കടകൾ തമ്മിൽ മാറും."),
            ("സ്വർണവിലയെക്കാൾ ജ്വല്ലറി ബിൽ കൂടുതലാകുന്നത് എന്തുകൊണ്ട്?",
             "വില സ്വർണത്തിന്റേത് മാത്രമാണ്. ബില്ലിൽ പണിക്കൂലി, സ്വർണത്തിനും പണിക്കൂലിക്കും 3% ജിഎസ്ടി, ചെറിയ ഹാൾമാർക്കിങ് ഫീസ് എന്നിവ ചേരുന്നു."),
        ],
        "h_cities": "കേരളത്തിലെ മറ്റ് നഗരങ്ങളിലെ സ്വർണവില",
        "foot": "കേരള സ്വർണവില പരസ്യങ്ങളില്ലാത്ത, സ്വതന്ത്രവും സൗജന്യവുമായ സൈറ്റാണ്. വില ഏകദേശമാണ്: ജ്വല്ലറിയുടെ അന്തിമ വില വ്യത്യാസപ്പെടാം; പണിക്കൂലി, ജിഎസ്ടി, ഹാൾമാർക്കിങ് എന്നിവ അധികമാണ്. സാമ്പത്തിക ഉപദേശമല്ല.",
        "bc_home": "കേരള സ്വർണവില",
    },
}


def _urls(base, lang, slug=None):
    if lang == "en":
        return base + (f"gold-rate-{slug}.html" if slug else "")
    return base + "ml/" + (f"gold-rate-{slug}.html" if slug else "")


def _path(lang, slug=None):
    d = "" if lang == "en" else "ml/"
    return d + (f"gold-rate-{slug}.html" if slug else ("index.html" if lang == "ml" else "index.html"))


def build_page(base, lang, city, rate, date, updated, days):
    t = TX[lang]
    other = "ml" if lang == "en" else "en"
    pre = "" if lang == "en" else "../"
    slug = city[0] if city else None
    cname = (city[1] if lang == "en" else city[2]) if city else None
    dist = (city[3] if lang == "en" else city[4]) if city else None
    r24, r18 = rc.gram(rate, 24), rc.gram(rate, 18)
    g, p = inr(rate), inr(rate * 8)
    f = {"c": cname or "", "cl": (city[5] if city else ""), "cn": (city[6] if city else ""), "d": dlabel(date, lang), "g": g, "p": p, "g24": inr(r24), "g18": inr(r18),
         "pb": inr(bill(rate, 8)[1]), "dist": dist or ""}
    url = _urls(base, lang, slug)
    other_url = _urls(base, other, slug)
    ft = dict(f)
    if city and lang == "en" and dist != cname:   # Kochi is searched as Ernakulam too
        ft["c"] = f"{cname} ({dist})"
    # Common older / alternative spellings people actually search (Trivandrum, Calicut, Cochin) go into the English title, heading and description.
    alias = {"thiruvananthapuram": "Trivandrum", "kozhikode": "Calicut", "kochi": "Cochin"}.get(slug) if (city and lang == "en") else None
    fd = dict(f)
    if alias:
        ft["c"] = f"{alias} ({cname})" if slug == "thiruvananthapuram" else (f"{cname} (Cochin, {dist})" if slug == "kochi" else f"{cname} ({alias})")
        fd["c"] = f"{alias} ({cname})" if slug == "thiruvananthapuram" else f"{cname} ({alias})"
    title = (t["city_title"] if city else t["home_title"]).format(**ft)
    if city and lang == "en" and slug in TITLE_TEST:
        title = f"Gold Rate in {cname} Today: 22 Carat ₹{g}/g | 24K, 18K"
        if len(title) > 62:   # a long district name: keep the prices inside what Google shows
            title = f"Gold Rate in {cname}: 22 Carat ₹{g}/g | 24K, 18K"
    if alias:
        title = {"thiruvananthapuram": f"Gold Rate in Trivandrum (Thiruvananthapuram) Today ₹{g}/g",
                 "kozhikode": f"Gold Rate in Kozhikode (Calicut) Today: 22 Carat ₹{g}/g",
                 "kochi": f"Gold Rate in Kochi (Cochin) Today: 22 Carat ₹{g}/g"}[slug]
    elif len(title) > 60:   # keep the whole title inside what Google shows
        title = title.replace(" | 24K, 18K", "").replace(" | 22K ₹" + g, "")
    desc = (t["city_desc"] if city else t["home_desc"]).format(**fd).replace("Price by weight, 10-day history and a jewellery price calculator.", "Weights, 10-day history and a price calculator.")
    if len(desc) > 160:   # long city names (Thiruvananthapuram)
        desc = desc.replace("Weights, 10-day history and a price calculator.", "10-day history and price calculator.")
    h1 = (t["city_h1"] if city else t["home_h1"]).format(**ft)
    where = (t["where_city"] if city else t["where_home"]).format(**f)
    lead = t["lead"].format(where=where, **{k: v for k, v in f.items() if k != "where"})
    _fb = t["faq_city"] if city else t["faq_home"]
    if city:
        _fb = [_fb[0], _fb[2]]   # the other generic questions are the same on every district page; they live on the guide pages
    faqs = [(q.format(**f), a.format(**f)) for q, a in _fb]
    if city and slug in NEARBY:
        _nm = {c_[0]: (c_[1] if lang == "en" else c_[2]) for c_ in CITIES}
        n1, n2 = _nm[NEARBY[slug][0]], _nm[NEARBY[slug][1]]
        b1 = inr(bill(rate, 1)[1])
        if lang == "en":
            faqs += [
                (f"What is the gold rate per gram in {ft['c']} today?",
                 f"On {f['d']}, 1 gram of 22K gold in {ft['c']} is ₹{g}, for the gold alone. With a 10% making charge and 3% GST an example bill for 1 gram is about ₹{b1}."),
                (f"Is the gold rate in {cname} the same as in {n1} and {n2}?",
                 f"Usually yes. Kerala jewellers mostly follow the one daily AKGSMA rate, so the 22K rate in {cname}, {n1} and {n2} is the same on a given day. Making charges, discounts and offers differ between shops."),
            ]
        else:
            faqs += [
                (f"{city[6]} ഇന്ന് 1 ഗ്രാം 22K സ്വർണത്തിന് എത്രയാണ് വില?",
                 f"{f['d']}-ന് {city[6]} 1 ഗ്രാം 22K സ്വർണത്തിന് ₹{g} ആണ് (സ്വർണത്തിന്റെ വില മാത്രം). 10% പണിക്കൂലിയും 3% ജിഎസ്ടിയും ചേർത്താൽ 1 ഗ്രാമിന് ഏകദേശം ₹{b1}."),
                (f"{cname}, {n1}, {n2} എന്നിവിടങ്ങളിലെ സ്വർണവില ഒന്നുതന്നെയാണോ?",
                 f"സാധാരണയായി അതെ. കേരളത്തിലെ ജ്വല്ലറികൾ AKGSMA-യുടെ ഒരേ ദിവസ നിരക്കാണ് പിന്തുടരുന്നത്; അതിനാൽ ഒരു ദിവസം ഈ സ്ഥലങ്ങളിൽ 22K വില ഒന്നുതന്നെ. പണിക്കൂലിയും ഓഫറുകളും കടകൾ തമ്മിൽ വ്യത്യാസപ്പെടും."),
            ]
        faqs = faqs[:-2] + faqs[-1:]   # the per-gram question repeats the first one

    # change versus the previous saved day
    ds = sorted(days.items())
    prev = [(d_, v) for d_, v in ds if d_ < date]
    month_html = drivers_html = ""
    if city:
        month_html, drivers_html, _xf = city_extras(lang, city, cname, rate, date, ds, pre)
        pass   # the four generic buyer questions are not repeated on every district page
        if slug in LOCAL:
            faqs += LOCAL[slug][lang][2]
        if slug in district_kms.KMS:
            faqs.append(district_kms.build(slug, lang, city[3], city[4], inr)[3])
    change = ""
    if prev:
        pd, pv = prev[-1]
        diff = round(rate - pv)
        key = "up" if diff > 0 else "down" if diff < 0 else "same"
        change = t[key].format(n=inr(abs(diff)), d=long_ml(pd) if lang == "ml" else dlabel(pd, lang))

    ld_faq = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
    crumbs = [{"@type": "ListItem", "position": 1, "name": t["bc_home"], "item": _urls(base, lang)}]
    if city:
        crumbs.append({"@type": "ListItem", "position": 2, "name": h1, "item": url})
    img_url = f"{base}img/rate-{slug or 'kerala'}.jpg"
    if lang == "ml":
        img_alt = f"{cname or 'കേരള'} സ്വർണവില ഇന്ന് ({dlabel(date, lang)}): 22K ഒരു പവൻ ₹{inr(rate * 8)}, ഗ്രാമിന് ₹{inr(rate)}"
    else:
        img_alt = (f"{cname or 'Kerala'} gold rate today ({dlabel(date, lang)}): 1 pavan 22K ₹{inr(rate * 8)}, "
                   f"22K ₹{inr(rate)}/g, 24K ₹{inr(rc.gram(rate, 24))}/g, 18K ₹{inr(rc.gram(rate, 18))}/g")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc,
         "inLanguage": t["lang"], "dateModified": updated, "isBasedOn": BASED_ON, "isPartOf": {"@type": "WebSite", "url": base, "name": "Kerala Gold Rate"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": img_url, "width": 1200, "height": 630, "caption": img_alt}},
        {"@type": "BreadcrumbList", "itemListElement": crumbs},
        {"@type": "FAQPage", "mainEntity": ld_faq},
    ]}
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    # tables
    pur = "".join(
        f"<tr><td>{k}K</td><td>₹{inr(rc.gram(rate, k))}</td><td>₹{inr(rc.pavan(rate, k))}</td></tr>" for k in KARATS)
    wt = ""
    for n, tag in WEIGHTS:
        gold, b = bill(rate, n)
        lbl = t["wt_lbl"][tag].format(n=n)
        wt += f"<tr><td>{lbl}</td><td>₹{inr(gold)}</td><td>₹{inr(b)}</td></tr>"
    # district pages already show weights by purity ("Gold price by weight and purity"), so this table would repeat it
    wt_block = "" if city else (f'<h2>{t["h_wt"]}</h2>\n<table class="rt"><tr><th>{t["wt_cols"][0]}</th><th>{t["wt_cols"][1]}</th><th>{t["wt_cols"][2]}</th></tr>{wt}</table>\n<p class="small">{t["wt_note"]}</p>')
    hist = ""
    last = ds[-10:][::-1]
    for i, (d_, v) in enumerate(last):
        j = len(ds) - 1 - i
        pv = ds[j - 1][1] if j > 0 else None
        if pv is None:
            ch = "–"
        else:
            df = v - pv
            ch = "–" if df == 0 else ("+" if df > 0 else "−") + "₹" + inr(abs(df))
        hist += f"<tr><td>{dlabel(d_, lang)}</td><td>₹{inr(v)}</td><td>{ch}</td></tr>"

    note = (t["city_note"] if city else t["home_note"]).format(**f)
    if city and lang == "ml" and f["c"] == f["dist"]:   # no doubled place name where town and district match
        note = f"കേരളമൊട്ടാകെ AKGSMA പ്രഖ്യാപിക്കുന്ന ഒരേ ദിവസത്തെ സ്വർണവിലയാണ് {f['dist']} ജില്ലയിലും ബാധകമാകുന്നത്." + note.split("ബാധകമാകുന്നത്.", 1)[1]
    local_html = ""
    if city and slug in LOCAL:
        _l = LOCAL[slug][lang]
        _h = f"{city[6]} സ്വർണം വാങ്ങുമ്പോൾ" if lang == "ml" else f"Buying gold in {cname}"
        local_html = f"<h2>{esc(_h)}</h2><p>{esc(_l[0])}</p><p>{esc(_l[1])}</p>"
        if slug in LOCAL_FACTS:
            _ft, _fs = LOCAL_FACTS[slug][lang]
            _sl = " · ".join(f'<a href="{u}" rel="noopener" target="_blank">{esc(n)}</a>' for n, u in _fs)
            _hh = f"{city[5]} സ്വർണ ചരിത്രം" if lang == "ml" else f"Gold history of {cname}"
            local_html += f'<h2>{esc(_hh)}</h2><p>{esc(_ft)}</p><p class="small">{"ഉറവിടം" if lang == "ml" else "Sources"}: {_sl}</p>'
        if slug in district_kms.KMS:
            _kh, _kp, _ks, _kf = district_kms.build(slug, lang, city[3], city[4], inr)
            _kp = [esc(x_) for x_ in _kp]
            _kp[1] = _kp[1].replace("ഗൾഫ് സ്വർണവില പേജ്", '<a href="gulf-gold-rate-today.html">ഗൾഫ് സ്വർണവില പേജ്</a>').replace("the Gulf gold rates page", '<a href="gulf-gold-rate-today.html">the Gulf gold rates page</a>')
            _ksl = " · ".join(f'<a href="{u}" rel="noopener" target="_blank">{esc(n)}</a>' for n, u in _ks)
            local_html += f'<h2>{esc(_kh)}</h2><p>{_kp[0]}</p><p>{_kp[1]}</p><p class="small">{"ഉറവിടം" if lang == "ml" else "Sources"}: {_ksl}</p>'
    range_html = ""
    near_html = ""
    more_html = ""
    if city:
        if lang == "en":
            more_html = (f'<h2>More gold rate pages</h2><ul class="list"><li><a href="gold-rate-1-gram-22k-today.html">1 gram gold rate today</a></li>'
                         f'<li><a href="gold-rate-1-pavan-kerala.html">1 pavan gold rate today</a></li>'
                         f'<li><a href="will-gold-rate-increase-in-kerala.html">Will the gold rate increase in Kerala?</a></li>'
                         f'<li><a href="gold-rate-history.html">Kerala gold rate history</a></li></ul>')
        else:
            more_html = (f'<h2>കൂടുതൽ സ്വർണവില പേജുകൾ</h2><ul class="list"><li><a href="gold-rate-1-gram-22k-today.html">1 ഗ്രാം 22K സ്വർണവില ഇന്ന്</a></li>'
                         f'<li><a href="gold-rate-1-pavan-kerala.html">1 പവൻ സ്വർണവില ഇന്ന്</a></li>'
                         f'<li><a href="will-gold-rate-increase-in-kerala.html">കേരളത്തിൽ സ്വർണവില കൂടുമോ?</a></li>'
                         f'<li><a href="../gold-rate-history.html">സ്വർണവില ചരിത്രം (English)</a></li></ul>')
    if city and lang == "en" and slug in NEARBY:
        nm = {c_[0]: c_[1] for c_ in CITIES}
        near = ", ".join(f'<a href="gold-rate-{s_}.html">{nm[s_]}</a>' for s_ in NEARBY[slug])
        near_html = f"<p>Buying near {esc(cname)}? The same daily rate applies in {near}. Compare the making charge and the final bill there as well.</p>"
    if city and lang == "en":
        recent = [(d_, v) for d_, v in ds if d_ <= date][-30:]
        if len(recent) >= 10:
            hi = max(recent, key=lambda x: x[1]); lo = min(recent, key=lambda x: x[1])
            avg = sum(v for _, v in recent) / len(recent)
            c_ = ft["c"]
            range_html = (f"<h2>{esc(c_)} gold rate: last {len(recent)} days</h2>"
                          f"<p>Over the last {len(recent)} saved days, 22K gold in {esc(c_)} was between ₹{inr(lo[1])} and ₹{inr(hi[1])} per gram "
                          f"(₹{inr(lo[1] * 8)} to ₹{inr(hi[1] * 8)} per pavan). The average was ₹{inr(avg)} per gram, or ₹{inr(avg * 8)} per pavan. "
                          f"The highest rate was on {dlabel(hi[0], lang)} and the lowest on {dlabel(lo[0], lang)}. "
                          f"Today’s rate of ₹{g} per gram is {'above' if rate > avg else 'below' if rate < avg else 'equal to'} that average.</p>")
    purwt_html = chart_html = year_html = calc_html = ""
    if city:
        L = {
            "en": dict(h_pw="Gold price by weight and purity", pw_cols=["Weight", "22K", "24K", "18K"], pw_note="Gold value only. Making charge and GST are extra. For prices in pavan, see the <a href=\"gold-rate-1-pavan-kerala.html\">1 pavan gold rate today</a>.",
                       h_ch="Gold rate chart", ch_lab="22K gold rate per gram. Touch or hover the chart to see 24K and 1 pavan.", h_yr="Gold rate a year ago",
                       h_calc="Gold price calculator", c_w="Weight (grams)", c_p="Purity", c_m="Making charge (%)", c_g="Add 3% GST",
                       r_gold="Gold value", r_mk="Making charge", r_gst="GST (3%)", r_tot="Total"),
            "ml": dict(h_pw="തൂക്കത്തിനും കാരറ്റിനും അനുസരിച്ചുള്ള സ്വർണവില", pw_cols=["തൂക്കം", "22K", "24K", "18K"], pw_note="സ്വർണത്തിന്റെ വില മാത്രം. പണിക്കൂലിയും ജിഎസ്ടിയും അധികമാണ്.",
                       h_ch="സ്വർണവില ചാർട്ട്", ch_lab="22K സ്വർണം ഗ്രാമിന്. 24K, പവൻ വില കാണാൻ ചാർട്ടിൽ തൊടുക.", h_yr="ഒരു വർഷം മുമ്പുള്ള സ്വർണവില",
                       h_calc="സ്വർണവില കാൽക്കുലേറ്റർ", c_w="തൂക്കം (ഗ്രാം)", c_p="പരിശുദ്ധി", c_m="പണിക്കൂലി (%)", c_g="3% ജിഎസ്ടി ചേർക്കുക",
                       r_gold="സ്വർണത്തിന്റെ വില", r_mk="പണിക്കൂലി", r_gst="ജിഎസ്ടി (3%)", r_tot="ആകെ"),
        }[lang]
        # B) weight x purity table
        rows = ""
        for n, tag in (((1, ""), (2, ""), (4, ""), (5, ""), (10, ""), (20, ""), (50, ""), (100, "")) if lang == "en" else
                       ((1, ""), (2, ""), (4, ""), (8, "p1"), (10, ""), (16, "p2"), (40, "p5"), (100, ""))):
            lbl = t["wt_lbl"][tag].format(n=n)
            rows += f"<tr><td>{lbl}</td>" + "".join(f"<td>₹{inr(rc.weight(rate, k, n))}</td>" for k in (22, 24, 18)) + "</tr>"
        purwt_html = (f'<h2>{L["h_pw"]}</h2><div style="overflow-x:auto"><table class="rt"><tr>' + "".join(f"<th>{c_}</th>" for c_ in L["pw_cols"]) +
                      f'</tr>{rows}</table></div><p class="small">{L["pw_note"]}</p>')
        # C) a year ago
        try:
            from datetime import date as _d, timedelta as _td
            d0 = _d.fromisoformat(date)
            tgt = d0.replace(year=d0.year - 1) if not (d0.month == 2 and d0.day == 29) else d0.replace(year=d0.year - 1, day=28)
            old_ = [(d_, v) for d_, v in ds if tgt - _td(days=10) <= _d.fromisoformat(d_) <= tgt]
            if old_:
                od, ov = old_[-1]
                diff = rate - ov
                pct = abs(diff) / ov * 100
                if lang == "en":
                    mv = "higher" if diff > 0 else "lower" if diff < 0 else "the same"
                    txt = (f"On {dlabel(od, lang)}, 1 pavan of 22K gold in {ft['c']} was ₹{inr(ov * 8)} (₹{inr(ov)} per gram). Today it is ₹{p}, "
                           + (f"which is ₹{inr(abs(diff) * 8)} or {pct:.1f}% {mv}." if diff else "unchanged."))
                else:
                    mv = "കൂടുതൽ" if diff > 0 else "കുറവ്"
                    txt = (f"{dlabel(od, lang)}-ന് {city[6]} 1 പവൻ 22K സ്വർണത്തിന് ₹{inr(ov * 8)} (ഗ്രാമിന് ₹{inr(ov)}) ആയിരുന്നു. ഇന്ന് ₹{p}; "
                           + (f"₹{inr(abs(diff) * 8)} അഥവാ {pct:.1f}% {mv}." if diff else "മാറ്റമില്ല."))
                year_html = f'<h2>{L["h_yr"]}</h2><p>{esc(txt)}</p>'
        except Exception:
            year_html = ""
        # D) interactive price chart: a static 30-day SVG for crawlers and no-JS, upgraded in the browser (range tabs, touch/hover tooltip)
        pts = [(d_, v) for d_, v in ds if d_ <= date][-30:]
        if len(pts) >= 10:
            W_, H_, mr_, mt_, mb_, ml_ = 640, 320, 84, 14, 30, 8
            lo_, hi_ = min(v for _, v in pts), max(v for _, v in pts)
            span = (hi_ - lo_) or 1
            xs = [ml_ + i * (W_ - ml_ - mr_) / (len(pts) - 1) for i in range(len(pts))]
            ys = [mt_ + (hi_ - v) / span * (H_ - mt_ - mb_ - 20) + 10 for _, v in pts]
            line = " ".join(f"{x_:.1f},{y_:.1f}" for x_, y_ in zip(xs, ys))
            area = f"{xs[0]:.1f},{H_ - mb_} " + line + f" {xs[-1]:.1f},{H_ - mb_}"
            static = (f'<svg viewBox="0 0 {W_} {H_}" role="img" aria-label="{esc(L["ch_lab"])}: ₹{inr(lo_)} – ₹{inr(hi_)}" style="width:100%;height:auto;display:block">'
                      f'<polygon points="{area}" fill="var(--lc)" opacity=".16"/>'
                      f'<polyline points="{line}" fill="none" stroke="var(--lc)" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>'
                      f'<text x="{W_ - 4}" y="{mt_ + 8}" text-anchor="end" font-size="18" fill="var(--muted)">₹{inr(hi_)}</text>'
                      f'<text x="{W_ - 4}" y="{H_ - mb_}" text-anchor="end" font-size="18" fill="var(--muted)">₹{inr(lo_)}</text></svg>')
            cfg = {"url": ("../" if lang == "ml" else "") + "data.json", "loc": "ml-IN" if lang == "ml" else "en-IN",
                   "k24": "24K", "k22": "22K", "pav": "പവൻ (22K)" if lang == "ml" else "1 pavan (22K)",
                   "lbl": L["ch_lab"], "tabs": ["1W", "1M", "3M", "6M", "1Y", "എല്ലാം" if lang == "ml" else "ALL"]}
            chart_html = (f'<h2>{L["h_ch"]}</h2><div class="lc" id="lc">{static}</div><p class="small">{esc(L["ch_lab"])}</p>'
                          '<script>(function(){var box=document.getElementById("lc");if(!box||!window.fetch||!window.Date)return;var C=' + json.dumps(cfg, ensure_ascii=False) + ';' + LIVE_CHART_JS + '})();</script>')
        # E) calculator: same design and behaviour as the home page calculator
        C = {
            "en": dict(h="Jewellery price calculator", pur="Gold purity", wt="Weight", g="Gram", p="Pavan (8 g)", t="Tola (11.66 g)", mk="Making charge (%)",
                       gi="Incl. 3% GST", gx="Excl. GST", bd="Estimated breakdown", tot="Total estimate", rate="{0} rate per gram", gold="Gold value ({0})",
                       making="Making ({0}%)", gst="GST (3%)", dec="Decrease weight", inc="Increase weight", pav="pav"),
            "ml": dict(h="ആഭരണ വില കാൽക്കുലേറ്റർ", pur="സ്വർണത്തിന്റെ കാരറ്റ്", wt="തൂക്കം", g="ഗ്രാം", p="പവൻ (8 ഗ്രാം)", t="തോല (11.66 ഗ്രാം)", mk="പണിക്കൂലി (%)",
                       gi="3% ജിഎസ്ടി ഉൾപ്പെടെ", gx="ജിഎസ്ടി ഒഴികെ", bd="ഏകദേശ വിലയുടെ വിശദാംശങ്ങൾ", tot="ആകെ ഏകദേശ തുക", rate="{0} ഒരു ഗ്രാമിന്റെ വില", gold="സ്വർണ മൂല്യം ({0})",
                       making="പണിക്കൂലി ({0}%)", gst="ജിഎസ്ടി (3%)", dec="ഭാരം കുറയ്ക്കുക", inc="ഭാരം കൂട്ടുക", pav="പവൻ"),
        }[lang]
        calc_html = (f'<h2>{C["h"]}</h2><div class="card gcx" id="gcx">'
                     f'<div class="cx-l" id="cx-lk">{C["pur"]}</div><div class="sg" role="group" aria-labelledby="cx-lk">'
                     '<button type="button" data-cx="k18" aria-pressed="false">18K</button><button type="button" data-cx="k21" aria-pressed="false">21K</button>'
                     '<button type="button" data-cx="k22" aria-pressed="true">22K</button><button type="button" data-cx="k24" aria-pressed="false">24K</button></div>'
                     f'<div class="cx-l" id="cx-lw">{C["wt"]}</div><div class="sg" role="group" aria-labelledby="cx-lw">'
                     f'<button type="button" data-cx="ug" aria-pressed="false">{C["g"]}</button><button type="button" data-cx="up" aria-pressed="true">{C["p"]}</button>'
                     f'<button type="button" data-cx="ut" aria-pressed="false">{C["t"]}</button></div>'
                     '<div class="cx-qp" id="cx-qp" role="group" aria-labelledby="cx-lw"></div>'
                     f'<div class="cx-st"><button type="button" class="cx-b" id="cx-mi" aria-label="{C["dec"]}">−</button><div class="cx-in"><input id="cx-w" type="number" inputmode="decimal" step="any" min="0" value="1" aria-labelledby="cx-lw"><span id="cx-uu" aria-hidden="true">{C["pav"]}</span></div>'
                     f'<button type="button" class="cx-b" id="cx-pl" aria-label="{C["inc"]}">+</button></div>'
                     f'<label class="cx-l" for="cx-m">{C["mk"]}</label><div class="cx-mk"><input id="cx-ms" type="range" min="0" max="30" step="0.5" value="10" aria-label="{C["mk"]}">'
                     '<div class="cx-in cx-mn"><input id="cx-m" type="number" inputmode="decimal" step="any" min="0" max="100" value="10"><span aria-hidden="true">%</span></div></div>'
                     '<div class="cx-l" id="cx-lg">GST</div><div class="sg" role="group" aria-labelledby="cx-lg">'
                     f'<button type="button" data-cx="gy" aria-pressed="true">{C["gi"]}</button><button type="button" data-cx="gn" aria-pressed="false">{C["gx"]}</button></div>'
                     f'<div class="cx-bd"><div class="cx-l">{C["bd"]}</div>'
                     '<div class="row"><span id="cx-t0"></span><span id="cx-v0"></span></div><div class="row"><span id="cx-t1"></span><span id="cx-v1"></span></div>'
                     '<div class="row"><span id="cx-t2"></span><span id="cx-v2"></span></div><div class="row"><span id="cx-t3"></span><span id="cx-v3"></span></div>'
                     f'<div class="cx-t"><span>{C["tot"]}</span><b id="cx-v4" aria-live="polite"></b></div></div></div>'
                     '<script>(function(){var R=' + str(int(round(rate))) + ',R18=' + str(rc.gram(rate, 18)) + ',PG=' + json.dumps(C["pav"], ensure_ascii=False) + ',L=' + json.dumps({"rate": C["rate"], "gold": C["gold"], "making": C["making"], "gst": C["gst"]}, ensure_ascii=False) + ';'
                     'var CX={k:22,u:"p",m:10,g:true},U={g:[1,"g"],p:[8,PG],t:[11.66,"tola"]},Q={g:[1,5,10,20,50],p:[1,2,3,4,5],t:[1,2,3,5,10]},S={g:1,p:.5,t:.5};'
                     'if(lang0()==="ml")U.g[1]="ഗ്രാം",U.t[1]="തോല";function lang0(){return document.documentElement.lang.slice(0,2)}'
                     'try{var c=JSON.parse(localStorage.getItem("kgr_cx")||"null");if(c){if([18,21,22,24].indexOf(c.k)>-1)CX.k=c.k;if(U[c.u])CX.u=c.u;if(c.m>=0&&c.m<=100)CX.m=c.m;CX.g=c.g!==false}}catch(e){}'
                     'function $(i){return document.getElementById(i)}function fm(v){return"₹"+Math.round(v).toLocaleString("en-IN")}function T(s,a){return s.replace("{0}",a)}'
                     'function quick(){var q=$("cx-qp"),a=Q[CX.u],w=parseFloat($("cx-w").value),h="",i;for(i=0;i<a.length;i++)h+=\'<button type="button" data-qw="\'+a[i]+\'" aria-pressed="\'+(w===a[i])+\'">\'+a[i]+"</button>";q.innerHTML=h}'
                     'function calc(){var pg=CX.k===18?R18:Math.round(R*CX.k/22),w=parseFloat($("cx-w").value),u=U[CX.u],m=parseFloat($("cx-m").value),gold=pg*(w>0?w:0)*u[0],mk=gold*(m>0?m:0)/100,gs=CX.g?(gold+mk)*.03:0,K=CX.k+"K",b=document.querySelectorAll("#gcx .sg button"),i,d;'
                     'for(i=0;i<b.length;i++){d=b[i].getAttribute("data-cx");b[i].setAttribute("aria-pressed",String(d==="k"+CX.k||d==="u"+CX.u||(d==="gy"&&CX.g)||(d==="gn"&&!CX.g)))}'
                     '$("cx-uu").textContent=u[1];quick();$("cx-t0").textContent=T(L.rate,K);$("cx-v0").textContent=fm(pg);$("cx-t1").textContent=T(L.gold,K);$("cx-v1").textContent=fm(gold);'
                     '$("cx-t2").textContent=T(L.making,m>0?m:0);$("cx-v2").textContent=fm(mk);$("cx-t3").textContent=L.gst;$("cx-v3").textContent=CX.g?fm(gs):"–";$("cx-v4").textContent=fm(gold+mk+gs)}'
                     'function save(){try{localStorage.setItem("kgr_cx",JSON.stringify(CX))}catch(e){}}'
                     '$("cx-m").value=CX.m;$("cx-ms").value=Math.min(30,CX.m);'
                     '$("gcx").addEventListener("click",function(ev){var b=ev.target.closest&&ev.target.closest(".sg button");if(!b)return;var d=b.getAttribute("data-cx"),t=d.charAt(0),v=d.slice(1),w0=parseFloat($("cx-w").value);'
                     'if(t==="k")CX.k=+v;else if(t==="u"){if(w0>0&&v!==CX.u)$("cx-w").value=+(w0*U[CX.u][0]/U[v][0]).toFixed(2);CX.u=v}else CX.g=v==="y";save();calc()});'
                     '$("cx-w").oninput=calc;$("cx-qp").addEventListener("click",function(ev){var b=ev.target.closest&&ev.target.closest("button");if(!b)return;$("cx-w").value=b.getAttribute("data-qw");calc()});'
                     'function nudge(dir){var w=parseFloat($("cx-w").value);w=w>0?w:0;$("cx-w").value=Math.max(0,Math.round((w+dir*S[CX.u])*100)/100);calc()}'
                     '$("cx-mi").onclick=function(){nudge(-1)};$("cx-pl").onclick=function(){nudge(1)};'
                     '$("cx-m").oninput=function(){var v=parseFloat(this.value);CX.m=v>=0?Math.min(100,v):0;$("cx-ms").value=Math.min(30,CX.m);save();calc()};'
                     '$("cx-ms").oninput=function(){CX.m=+this.value;$("cx-m").value=CX.m;save();calc()};calc()})();</script>')
    # rate by purity: three buttons (24K / 22K / 18K) like the home page on district pages, the plain table elsewhere
    if city:
        K3 = {"en": ("Per gram", "Per pavan (8 g)", "Per 10 g"), "ml": ("ഗ്രാമിന്", "പവന് (8 ഗ്രാം)", "10 ഗ്രാമിന്")}[lang]
        pur_html = (f'<h2>{t["h_pur"]}</h2><div class="card gcx" id="kp"><div class="sg" role="group" aria-label="{esc(t["h_pur"])}">'
                    + "".join(f'<button type="button" data-k="{k}" aria-pressed="{"true" if k == 22 else "false"}">{k}K</button>' for k in (24, 22, 18)) + '</div>'
                    f'<div class="row"><span>{K3[0]}</span><b id="kp-g">₹{inr(rate)}</b></div>'
                    f'<div class="row"><span>{K3[1]}</span><b id="kp-p">₹{inr(rate * 8)}</b></div>'
                    f'<div class="row"><span>{K3[2]}</span><b id="kp-t">₹{inr(rate * 10)}</b></div></div>'
                    f'<p>{t["pur_note"]}</p>'
                    '<script>(function(){var R=' + str(int(round(rate))) + ',R18=' + str(rc.gram(rate, 18)) + ',b=document.querySelectorAll("#kp .sg button"),n=new Intl.NumberFormat("en-IN",{maximumFractionDigits:0});'
                    'function s(k){for(var i=0;i<b.length;i++)b[i].setAttribute("aria-pressed",String(+b[i].getAttribute("data-k")===k));'
                    'var g=k===18?R18:Math.round(R*k/22);document.getElementById("kp-g").textContent="₹"+n.format(Math.round(g));document.getElementById("kp-p").textContent="₹"+n.format(Math.round(g*8));document.getElementById("kp-t").textContent="₹"+n.format(Math.round(g*10))}'
                    'try{var c=JSON.parse(localStorage.getItem("kgr_cx")||"null");if(c&&(c.k===24||c.k===18))s(c.k)}catch(e){}'
                    'document.getElementById("kp").addEventListener("click",function(ev){var x=ev.target.closest&&ev.target.closest("button");if(!x)return;var k=+x.getAttribute("data-k");s(k);'
                    'try{var c=JSON.parse(localStorage.getItem("kgr_cx")||"{}")||{};c.k=k;localStorage.setItem("kgr_cx",JSON.stringify(c))}catch(e){}})})();</script>')
    else:
        pur_html = (f'<h2>{t["h_pur"]}</h2><table class="rt"><tr><th>{t["pur_cols"][0]}</th><th>{t["pur_cols"][1]}</th><th>{t["pur_cols"][2]}</th></tr>{pur}</table>'
                    f'<p>{t["pur_note"]}</p>')
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
    nav_names = t["nav"]
    home_href = "./" if lang == "en" else "./"
    cur = ' aria-current="page"' if not city else ""
    oprefix = "" if lang == "en" else "../"
    nav = (f'<a href="{home_href}"{cur}>{nav_names[0]}</a>'
           f'<a href="{pre}about.html">{nav_names[1]}</a><a href="{pre}contact.html">{nav_names[2]}</a>'
           f'<a href="{pre}privacy.html">{nav_names[3]}</a>'
           f'<a href="{oprefix}{_rel_other(other, slug)}" hreflang="{TX[other]["lang"]}" lang="{TX[other]["lang"]}">{t["other"]}</a>')
    hl = {"en": base + (f"gold-rate-{slug}.html" if slug else ""), "ml": base + "ml/" + (f"gold-rate-{slug}.html" if slug else "")}
    en_alt = hl["en"]
    ml_alt = hl["ml"]
    head = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{esc(title)}</title>",
        f'<meta name="description" content="{esc(desc)}">',
        f'<link rel="canonical" href="{url}">',
        f'<link rel="alternate" hreflang="en-IN" href="{en_alt}">',
        f'<link rel="alternate" hreflang="ml-IN" href="{ml_alt}">',
        f'<link rel="alternate" hreflang="x-default" href="{en_alt}">',
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">',
        '<meta name="theme-color" content="#0E3B2E">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Kerala Gold Rate">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{img_url}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{esc(img_alt)}">',
        f'<meta property="og:locale" content="{t["locale"]}">',
        f'<meta property="og:updated_time" content="{esc(updated)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc(title)}">',
        f'<meta name="twitter:description" content="{esc(desc)}">',
        f'<meta name="twitter:image" content="{img_url}">',
        f'<meta name="twitter:image:alt" content="{esc(img_alt)}">',
        f'<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">',
        f'<link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">',
        f'<link rel="stylesheet" href="{pre}pages.css">',
        f'<script src="{pre}bg.js" defer></script>',
        f'<script type="application/ld+json">{ld_json}</script>',
    ]
    setlang = f"try{{localStorage.setItem('kgr_lang','{lang}')}}catch(e){{}}"
    body = f"""<header class="top"><div class="top-in"><a class="brand" href="./"><img src="{pre}logo-mark.svg" width="30" height="30" alt=""><span>{t["brand"]}</span></a><nav aria-label="Pages">{nav}</nav></div><div class="zari" aria-hidden="true"></div></header>
<section class="phero"><span class="gems" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></span><div class="phero-in">
<h1>{esc(h1)}</h1>
<p class="lead">{esc(lead)}</p>
{stamp_html(updated, lang)}
<div class="rate-card"><div><span class="rk">22K {t["per_g"]}</span><span class="rv">₹{g}</span></div><div><span class="rk">22K {t["per_p"]}</span><span class="rv">₹{p}</span></div></div>
<p class="small">{esc(change)}</p>
</div></section>
<main class="page">

{pur_html}
{chart_html}
{calc_html}
{purwt_html}

{wt_block}

<h2>{t["h_hist"]}</h2>
<table class="rt"><tr><th>{t["hist_cols"][0]}</th><th>{t["hist_cols"][1]}</th><th>{t["hist_cols"][2]}</th></tr>{hist}</table>
<p class="small"><a href="{pre}gold-rate-history.html">{"2025 മുതലുള്ള കേരള സ്വർണവില ചരിത്രം" if lang == "ml" else "Full Kerala gold rate history since 2025"}</a></p>
{year_html}
{range_html}
{month_html}

<div class="box"><a class="btn" href="{pre or './'}" onclick="{setlang}">{t["cta"]}</a><p class="small">{t["cta_sub"]}</p></div>

<h2>{t["h_note"]}</h2>
<p>{esc(note)}</p>
{local_html}
{near_html}
{more_html}
<p class="small">{t["src"].format(p=pre)}</p>

<h2>{t["h_faq"]}</h2>
<div class="faq">{faq_html}</div>

<figure class="rc"><img src="{pre}img/rate-{slug or 'kerala'}.jpg" width="1200" height="630" loading="lazy" decoding="async" alt="{esc(img_alt)}"><figcaption>{esc(cname or ("കേരള" if lang == "ml" else "Kerala"))} {"സ്വർണവില" if lang == "ml" else "gold rate card"}, {dlabel(date, lang)}</figcaption></figure>

{districts_grid(lang, exclude=slug)}
</main>
<footer><div class="foot-in"><p>{t["foot"]} <a href="https://www.instagram.com/keralagoldrates.in/" rel="me noopener" target="_blank">Instagram</a></p></div></footer>"""
    doc = f'<!doctype html>\n<html lang="{t["lang"]}">\n<head>\n' + "\n".join(head) + f"\n</head>\n<body>\n{body}\n</body>\n</html>\n"
    return doc


def _rel_other(other, slug):
    """Path from the site root to the other-language version of this page."""
    if other == "ml":
        return "ml/" + (f"gold-rate-{slug}.html" if slug else "")
    return f"gold-rate-{slug}.html" if slug else ""


def all_pages(base, rate, date, updated, days):
    """Return {relative path: html} for every generated page."""
    out = {}
    for lang in ("en", "ml"):
        for c in CITIES:
            out[_path(lang, c[0])] = build_page(base, lang, c, rate, date, updated, days)
    return out


def page_urls(base):
    urls = [base + "ml/"]
    for c in CITIES:
        urls.append(base + f"gold-rate-{c[0]}.html")
        urls.append(base + f"ml/gold-rate-{c[0]}.html")
    return urls


def districts_grid(lang="en", exclude=None):
    """Home page: a 2-column grid of district cards that link to every district page (static HTML for crawlers)."""
    pin = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M12 21s7-5.6 7-11a7 7 0 0 0-14 0c0 5.4 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/></svg>')
    arr = ('<svg class="da" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>')
    if lang == "bi":   # the root home page switches language in the browser
        both = lambda e, m: f'<span class="bi"><span class="s-en">{e}</span><span class="s-ml" lang="ml">{m}</span></span>'
        cards = "".join(
            f'<a class="dc" href="gold-rate-{c[0]}.html"><span class="dp">{pin}</span>{arr}<span class="sr">{both("Gold rate in ", "")}</span>'
            f'<span class="dn">{both(c[1], c[2])}</span><span class="sr">{both("", " സ്വർണവില")}</span>'
            f'<span class="dt">{both("Today\u2019s rate", "ഇന്നത്തെ വില")}</span></a>' for c in CITIES if c[0] != exclude)
        return (f'<section class="blk b-dist" id="districts" aria-labelledby="s-dist"><h2 id="s-dist">{both("Gold rate across Kerala", "കേരളത്തിലെ വിവിധ ജില്ലകളിലെ സ്വർണവില")}</h2>'
                f'<p class="dsub">{both("Today\u2019s rate in every district", "എല്ലാ ജില്ലകളിലെയും ഇന്നത്തെ വില")}</p><div class="dg">{cards}</div></section>')
    if lang == "ml":
        h, sub, tag, idx = "കേരളത്തിലെ വിവിധ ജില്ലകളിലെ സ്വർണവില", "എല്ലാ ജില്ലകളിലെയും ഇന്നത്തെ വില", "ഇന്നത്തെ വില", 2
    else:
        h, sub, tag, idx = "Gold rate across Kerala", "Today\u2019s rate in every district", "Today\u2019s rate", 1
    pre, post = ('', '<span class="sr"> സ്വർണവില</span>') if lang == "ml" else ('<span class="sr">Gold rate in </span>', '')
    cards = "".join(
        f'<a class="dc" href="gold-rate-{c[0]}.html"><span class="dp">{pin}</span>{arr}{pre}<span class="dn">{c[idx]}</span>{post}<span class="dt">{tag}</span></a>'
        for c in CITIES if c[0] != exclude)
    return (f'<section class="blk b-dist" id="districts" aria-labelledby="s-dist"><h2 id="s-dist">{h}</h2>'
            f'<p class="dsub">{sub}</p><div class="dg">{cards}</div></section>')


def cities_nav(base, lang="en"):
    """Footer of the home page: only the language switch. The district links live in the district grid (districts_grid)."""
    if lang == "ml":
        return '<nav class="fl" aria-label="Language"><a href="../" lang="en" hreflang="en-IN">English</a></nav>'
    return '<nav class="fl" aria-label="Language"><a href="ml/" lang="ml" hreflang="ml-IN">മലയാളത്തിൽ</a></nav>'


def home_months_block(days, date):
    """Collapsed 'gold price movement by month' list for the home page: for each of the last 6 months the first and last
    saved 22K rate, the highest and lowest day and the change in %, with a link to that month's page. Worked out from saved days only."""
    import month_gen, month_ml_gen
    ms = month_gen.months(days)[::-1]
    if not ms:
        return ""
    R = lambda n: "\u20b9" + inr(n)
    dd = lambda d_, lg: f"{int(d_[8:10])} {MONTHS[lg][int(d_[5:7]) - 1]}"
    bi = lambda en, ml: f'<span class="bi"><span class="s-en">{en}</span><span class="s-ml" lang="ml">{ml}</span></span>'
    items = ""
    for ym in ms:
        rows = sorted((d_, v) for d_, v in days.items() if d_[:7] == ym and d_ <= date)
        if not rows:
            continue
        first, last = rows[0], rows[-1]
        hi, lo = max(rows, key=lambda x: (x[1], x[0])), min(rows, key=lambda x: (x[1], x[0]))
        tr = (last[1] - first[1]) / first[1] * 100
        arrow = "\u25b2" if tr > 0 else ("\u25bc" if tr < 0 else "\u2013")
        word_en = "Rising" if tr > 0 else ("Falling" if tr < 0 else "Flat")
        word_ml = "കൂടുന്നു" if tr > 0 else ("കുറയുന്നു" if tr < 0 else "മാറ്റമില്ല")
        mn_en = month_gen.name(ym)
        mn_ml = f"{month_ml_gen.MONTHS_ML[int(ym[5:7]) - 1]} {ym[:4]}"
        items += (
            f'<details class="wtb-d mv"><summary>{bi(f"Gold price movement in Kerala, {mn_en}", f"{mn_ml}: കേരളത്തിലെ സ്വർണവിലയിലെ മാറ്റം")} '
            f'<small class="{"u" if tr > 0 else "d" if tr < 0 else "z"}">{arrow} {abs(tr):.1f}%</small></summary>'
            '<table class="wtb">'
            f'<tr><td>{bi("First rate", "ആദ്യ നിരക്ക്")} ({dd(first[0], "en")})</td><td>{R(first[1])}</td></tr>'
            f'<tr><td>{bi("Last rate", "അവസാന നിരക്ക്")} ({dd(last[0], "en")})</td><td>{R(last[1])}</td></tr>'
            f'<tr><td>{bi("Highest rate", "ഏറ്റവും ഉയർന്ന വില")} ({dd(hi[0], "en")})</td><td>{R(hi[1])}</td></tr>'
            f'<tr><td>{bi("Lowest rate", "ഏറ്റവും കുറഞ്ഞ വില")} ({dd(lo[0], "en")})</td><td>{R(lo[1])}</td></tr>'
            f'<tr><td>{bi("Price trend", "വിലയിലെ പ്രവണത")}</td><td>{bi(word_en, word_ml)} ({"+" if tr > 0 else "\u2212" if tr < 0 else ""}{abs(tr):.2f}%)</td></tr>'
            f'</table><p class="leg"><a href="{month_gen.slug(ym)}">{bi(f"Daily rates for {mn_en}", f"{mn_ml}: ദിവസ നിരക്കുകൾ")}</a></p></details>')
    return (
        '<details class="wtb-d" id="monthly"><summary>' + bi("Kerala gold rate by month (22K per gram)", "മാസംതോറുമുള്ള കേരള സ്വർണവില (22K ഗ്രാമിന്)") + '</summary>'
        + items + '</details>')


def home_rates_html(rate, r18, date, days):
    """Static (no JavaScript) tables for the home page: all karats today and the last 10 days of the 22K rate."""
    # one source value (the 22K rate): 24K and 18K are worked out from it and rounded to a whole-rupee gram rate,
    # and pavan / 10 g are multiples of that rounded gram rate, so the table agrees with the meta description and JS
    r24 = round(rc.gram(rate, 24))
    r18 = round(rc.gram(rate, 18))
    rows = ""
    ds = sorted(days.items())
    prev = [v for d_, v in ds if d_ < date]
    pv22 = prev[-1] if prev else None

    def _chg(k, r):
        """small up/down note against the previous saved day (same rounding as today's rate)"""
        if pv22 is None:
            return ""
        df = r - rc.computed(pv22, k)  # today's shown figure minus the previous day's shown figure
        if df == 0:
            return ""
        return f'<small class="{"u" if df > 0 else "d"}">{"\u25b2" if df > 0 else "\u25bc"} \u20b9{inr(abs(df))}</small>'

    for k, r, tag in ((24, r24, ' <small>' + _cbi('24 carat', '24 കാരറ്റ്') + '</small>'), (22, rate, ' <small>' + _cbi('22 carat \u00b7 916 Hallmark', '22 കാരറ്റ് \u00b7 916 ഹാൾമാർക്ക്') + '</small>'), (18, r18, ' <small>' + _cbi('18 carat', '18 കാരറ്റ്') + '</small>')):
        cls = ' class="sel"' if k == 22 else ""
        rows += (f"<tr{cls}><td>{k}K{tag}</td><td>\u20b9{inr(r)}{_chg(k, r)}</td><td>\u20b9{inr(r * 8)}</td><td>\u20b9{inr(r * 10)}</td></tr>")
    gold10 = rate * 10
    mk = round(gold10 * MAKING)
    gs = round((gold10 + mk) * GST)
    bill_p = (
        '<p class="sum"><span class="s-en"><b>Example bill, 10 g of 22K today:</b> gold \u20b9' + inr(gold10) + ' + making charge \u20b9' + inr(mk)
        + ' (10% assumed; each jeweller sets its own) + GST \u20b9' + inr(gs) + ' (3%) = about \u20b9' + inr(gold10 + mk + gs) + '. Change arrows compare with the previous day.</span>'
        '<span class="s-ml" lang="ml"><b>ഇന്നത്തെ നിരക്കിൽ 10 ഗ്രാം 22K ആഭരണത്തിന്റെ ഏകദേശ ബിൽ:</b> സ്വർണം \u20b9' + inr(gold10) + ' + പണിക്കൂലി \u20b9' + inr(mk)
        + ' (10% എന്ന് കണക്കാക്കി; ജ്വല്ലറി അനുസരിച്ച് മാറും) + ജിഎസ്ടി \u20b9' + inr(gs) + ' (3%) = ഏകദേശം \u20b9' + inr(gold10 + mk + gs) + '. അമ്പടയാളങ്ങൾ തലേദിവസത്തെ വിലയുമായുള്ള വർധനയോ കുറവോ സൂചിപ്പിക്കുന്നു.</span></p>')
    import month_gen
    import month_ml_gen
    ms = month_gen.months(days)[::-1]
    import os
    more = [("highest-gold-rate-kerala.html", "Highest gold rate in Kerala"), ("gold-rate-dubai-vs-kerala.html", "Gold rate Dubai vs Kerala"), ("gold-rate-1-pavan-kerala.html", "1 pavan gold rate"), ("gold-guides.html", "Gold buying guides")]
    root = os.path.dirname(os.path.abspath(__file__))
    more_links = ' · '.join(f'<a href="{h}" data-i18n>{t}</a>' for h, t in more if os.path.exists(os.path.join(root, h)))
    more_links = f'<p class="leg">{more_links}</p>' if more_links else ''
    month_links = ('<p class="leg"><span data-i18n>Daily rates by month</span>: ' + ' · '.join(f'<a href="{month_gen.slug(m)}">' + _cbi(month_gen.name(m), f"{month_ml_gen.MONTHS_ML[int(m[5:7]) - 1]} {m[:4]}") + '</a>' for m in ms) + '</p>') if ms else ''
    hist = ""
    last = ds[-10:][::-1]
    for i, (d_, v) in enumerate(last):
        j = len(ds) - 1 - i
        pv = ds[j - 1][1] if j > 0 else None
        if pv is None:
            ch = "\u2013"
        else:
            df = v - pv
            ch = "\u2013" if df == 0 else ("+" if df > 0 else "\u2212") + "\u20b9" + inr(abs(df))
        hist += f"<tr><td>{dlabel(d_, 'en')}</td><td>\u20b9{inr(v)}</td><td>\u20b9{inr(v * 8)}</td><td>{ch}</td></tr>"
    return (
        '<div class="card" id="rates">'
        '<div class="sub-h" style="margin-top:0" data-i18n>Kerala gold rate today by carat (22K, 24K, 18K)</div>'
        '<table class="wtb"><tr><th data-i18n>Carat</th><th data-i18n>Per gram</th><th data-i18n>Per pavan (8 g)</th><th data-i18n>Per 10 g</th></tr>'
        f'{rows}</table>' + bill_p +
        '<details class="wtb-d"><summary data-i18n>Last 10 days (22K)</summary>'
        '<table class="wtb"><tr><th data-i18n>Date</th><th data-i18n>Per gram</th><th data-i18n>Per pavan (8 g)</th><th data-i18n>Change</th></tr>'
        f'{hist}</table></details>'
        + home_months_block(days, date) +
        '<p class="leg"><a href="gold-rate-history.html" data-i18n>Full Kerala gold rate history since 2025</a></p>'
        + month_links + more_links +
        '</div>')

def home_jump_index():
    """Collapsed 'On this page' list: keyword links to the sections of the home page (English + Malayalam)."""
    bi = lambda en, ml: f'<span class="bi"><span class="s-en">{en}</span><span class="s-ml" lang="ml">{ml}</span></span>'
    items = [
        ("rates", "Kerala gold rate today by carat (22K, 24K, 18K)", "ഇന്നത്തെ കേരള സ്വർണവില കാരറ്റ് അനുസരിച്ച്"),
        ("update", "Latest update on the Kerala gold rate", "കേരള സ്വർണവില: ഏറ്റവും പുതിയ വിവരം"),
        ("monthly", "Gold price movement in Kerala by month", "മാസംതോറുമുള്ള സ്വർണവിലയിലെ മാറ്റം"),
        ("b30", "Kerala gold rate chart: 7 days to all time", "കേരള സ്വർണവില ചാർട്ട്"),
        ("dh", "Gold rate in Kerala day by day", "ദിവസേനയുള്ള സ്വർണവില"),
        ("gcx", "Gold jewellery price calculator", "സ്വർണാഭരണ വില കാൽക്കുലേറ്റർ"),
        ("guide", "Good time to buy gold in Kerala?", "സ്വർണം വാങ്ങാൻ നല്ല സമയമാണോ?"),
        ("faq", "Kerala gold rate FAQ", "സ്വർണവില: സാധാരണ ചോദ്യങ്ങൾ"),
        ("districts", "Gold rate in every Kerala district", "കേരളത്തിലെ എല്ലാ ജില്ലകളിലെയും സ്വർണവില"),
        ("more-an", "Market analysis, global drivers and buying strategy", "വിപണി വിശകലനം, ആഗോള ഘടകങ്ങൾ, വാങ്ങൽ തന്ത്രം"),
    ]
    lis = "".join(f'<li><a href="#{i}">{bi(en, ml)}</a></li>' for i, en, ml in items)
    return ('<div class="card jump"><details class="wtb-d"><summary>' + bi("On this page", "ഈ പേജിൽ") + '</summary>'
            f'<ul class="list">{lis}</ul></details></div>')


THEME_ML = {
    "Fed and interest rates": "ഫെഡറൽ റിസർവും പലിശ നിരക്കും", "US dollar": "യുഎസ് ഡോളർ", "Rupee": "രൂപ",
    "Inflation and jobs data": "പണപ്പെരുപ്പവും തൊഴിൽ കണക്കുകളും", "Geopolitics and safe haven": "ഭൗമരാഷ്ട്രീയവും സുരക്ഷിത നിക്ഷേപവും",
    "Trade and tariffs": "വ്യാപാരവും തീരുവയും", "Central bank buying": "കേന്ദ്ര ബാങ്കുകളുടെ വാങ്ങൽ", "ETF and demand": "ഇടിഎഫും ഡിമാൻഡും",
}


def home_daily_update(rate, date, days, gdata=None):
    """A short written daily update (English + Malayalam) for the home page. Every sentence is worked out from saved data:
    the Kerala rate history (data.json) and, when present, the global gold / USD-INR series and headline themes (global.json).
    No cause is stated that the data does not show."""
    ds = sorted((d_, v) for d_, v in days.items() if d_ <= date)
    if len(ds) < 3:
        return ""
    r24, r18 = round(rc.gram(rate, 24)), round(rc.gram(rate, 18))
    pd_, pv = ds[-2]
    dd = rate - pv
    last7, last30 = ds[-7:], ds[-30:]
    avg7 = round(sum(v for _, v in last7) / len(last7))
    hi, lo = max(last30, key=lambda x: (x[1], x[0])), min(last30, key=lambda x: (x[1], x[0]))
    pos = (rate - lo[1]) / (hi[1] - lo[1]) * 100 if hi[1] != lo[1] else 50
    R = lambda n: "\u20b9" + inr(n)
    dm = lambda d_, lg: f"{int(d_[8:10])} {MONTHS[lg][int(d_[5:7]) - 1]}"
    full = lambda d_: f"{int(d_[8:10])} {MONTHS_LONG_EN[int(d_[5:7]) - 1]} {d_[:4]}"
    B = lambda s: f"<b>{s}</b>"

    def both(en, ml):
        return f'<p class="sum"><span class="s-en">{en}</span><span class="s-ml" lang="ml">{ml}</span></p>'

    if dd == 0:
        ch_en = f"unchanged from {dm(pd_, 'en')}"
        ch_ml = f"{dm(pd_, 'ml')}-ലെ നിരക്കിൽ മാറ്റമില്ല"
    else:
        up = dd > 0
        ch_en = f"{'up' if up else 'down'} {R(abs(dd))} per gram ({R(abs(dd) * 8)} per pavan) from {dm(pd_, 'en')}"
        ch_ml = f"{dm(pd_, 'ml')}-നെ അപേക്ഷിച്ച് ഗ്രാമിന് {R(abs(dd))} ({R(abs(dd) * 8)} പവന്) {'കൂടി' if up else 'കുറഞ്ഞു'}"
    p1 = both(
        f"{B('Kerala gold rate today, ' + full(date))}: 22K gold is {R(rate)} per gram ({R(rate * 8)} per pavan), 24K {R(r24)} and 18K {R(r18)} per gram. The 22K rate is {ch_en}.",
        f"{B('ഇന്നത്തെ കേരള സ്വർണവില, ' + dm(date, 'ml') + ' ' + date[:4])}: 22K ഗ്രാമിന് {R(rate)} (പവന് {R(rate * 8)}), 24K {R(r24)}, 18K {R(r18)}. 22K നിരക്ക് {ch_ml}.")
    p2 = both(
        f"Over the last {len(last7)} saved days the 22K rate averaged {R(avg7)} per gram, so today is {R(abs(rate - avg7))} {'above' if rate >= avg7 else 'below'} that average. "
        f"In the last {len(last30)} days it has been as high as {R(hi[1])} ({dm(hi[0], 'en')}) and as low as {R(lo[1])} ({dm(lo[0], 'en')}); today sits {pos:.0f}% of the way up that range.",
        f"കഴിഞ്ഞ {len(last7)} ദിവസത്തെ 22K ശരാശരി ഗ്രാമിന് {R(avg7)}; ഇന്നത്തെ നിരക്ക് അതിനേക്കാൾ {R(abs(rate - avg7))} {'കൂടുതലാണ്' if rate >= avg7 else 'കുറവാണ്'}. "
        f"കഴിഞ്ഞ {len(last30)} ദിവസത്തിൽ ഏറ്റവും ഉയർന്ന വില {R(hi[1])} ({dm(hi[0], 'ml')}), ഏറ്റവും കുറഞ്ഞ വില {R(lo[1])} ({dm(lo[0], 'ml')}); കഴിഞ്ഞ {len(last30)} ദിവസത്തെ ഏറ്റവും കുറഞ്ഞതും കൂടിയതുമായ വിലകൾക്കിടയിൽ ഇന്നത്തെ വില {pos:.0f}% സ്ഥാനത്താണ്.")
    p3 = ""
    g = (gdata or {}).get("gold") or {}
    gk = sorted(g)
    if len(gk) >= 2:
        a, b = gk[-2], gk[-1]
        gp = (g[b] - g[a]) / g[a] * 100
        fx = (gdata or {}).get("usdinr") or {}
        fk = sorted(fx)
        fx_en = f" USD/INR was {fx[fk[-1]]:.2f} on {dm(fk[-1], 'en')}." if fk else ""
        fx_ml = f" {dm(fk[-1], 'ml')}-ന് ഡോളർ-രൂപ നിരക്ക് {fx[fk[-1]]:.2f} ആയിരുന്നു." if fk else ""
        th = ((gdata or {}).get("themes") or {})
        cn = th.get("counts") or {}
        top = sorted(((k, v) for k, v in cn.items() if v > 0), key=lambda x: -x[1])[:3]
        n = th.get("n") or 0
        th_en = th_ml = ""
        if top and n:
            names = [f"{k if k in ('US dollar', 'Fed and interest rates') else k.lower()} ({v})" for k, v in top]
            th_en = f" Of the latest {n} gold headlines we track, the most common themes are " + (", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]) + "."
            th_ml = f" ഞങ്ങൾ നിരീക്ഷിക്കുന്ന ഏറ്റവും പുതിയ {n} സ്വർണ വാർത്തകളിൽ " + ", ".join(f"{v} എണ്ണം {THEME_ML.get(k, k)} പരാമർശിക്കുന്നു" for k, v in top) + "."
        p3 = both(
            f"International gold futures were {B('$' + format(g[b], ',.0f'))} an ounce on {dm(b, 'en')}, {'up' if gp > 0 else 'down'} {abs(gp):.1f}% from {dm(a, 'en')}.{fx_en}{th_en}",
            f"അന്താരാഷ്ട്ര സ്വർണ ഫ്യൂച്ചേഴ്സ് {dm(b, 'ml')}-ന് ഔൺസിന് {B('$' + format(g[b], ',.0f'))}; {dm(a, 'ml')}-നെ അപേക്ഷിച്ച് {abs(gp):.1f}% {'കൂടി' if gp > 0 else 'കുറഞ്ഞു'}.{fx_ml}{th_ml}")
    src = both(
        "Kerala rate: AKGSMA board rate once posted (about 10 am IST). Global figures: Yahoo Finance gold futures and ECB exchange rates; headline themes are counted from Google News. Rates are indicative and not a forecast.",
        "കേരള നിരക്ക്: AKGSMA ബോർഡ് നിരക്ക് (ഏകദേശം രാവിലെ 10 മണിക്ക്). ആഗോള കണക്കുകൾ: Yahoo Finance ഗോൾഡ് ഫ്യൂച്ചേഴ്സും ECB വിനിമയ നിരക്കും; വാർത്താ വിഷയങ്ങൾ Google News-ൽ നിന്ന് എണ്ണിയത്. നിരക്കുകൾ സൂചകം മാത്രം, പ്രവചനമല്ല.")
    return ('<div class="card daily-up" id="update"><details class="wtb-d"><summary><span class="s-en">Latest update on the Kerala gold rate</span>'
            '<span class="s-ml" lang="ml">കേരള സ്വർണവില: ഏറ്റവും പുതിയ വിവരം</span></summary>' + p1 + p2 + p3 + src + '</details></div>')


def home_summary_lines(rate, date, days):
    """One short line (English + Malayalam) for each section the page draws with JavaScript, written into the HTML.
    Worked out only from the saved daily rates. Returns {"chart","day","calc","ma","st"} -> html, or {} when too little data."""
    ds = sorted((d_, v) for d_, v in days.items() if d_ <= date)
    if len(ds) < 2:
        return {}
    last7, last30 = ds[-7:], ds[-30:]
    avg7 = sum(v for _, v in last7) / len(last7)
    avg30 = sum(v for _, v in last30) / len(last30)
    hi, lo = max(last30, key=lambda x: (x[1], x[0])), min(last30, key=lambda x: (x[1], x[0]))
    first = last30[0]
    chg = rate - first[1]
    pos = (rate - lo[1]) / (hi[1] - lo[1]) * 100 if hi[1] != lo[1] else 50
    mv = [last30[i][1] - last30[i - 1][1] for i in range(1, len(last30))]
    ups, downs = sum(1 for m in mv if m > 0), sum(1 for m in mv if m < 0)
    gold, total = bill(rate, 10)
    pd_, pv = ds[-2]
    dd = rate - pv
    dm = lambda d_, lg: f"{int(d_[8:10])} {MONTHS[lg][int(d_[5:7]) - 1]}"
    R = lambda n: "\u20b9" + inr(n)
    B = lambda t: f"<b>{t}</b>"
    pct = f"{abs(chg) / first[1] * 100:.1f}%"
    da = abs(rate - avg30)

    def both(en, ml):
        return f'<p class="sum"><span class="s-en">{en}</span><span class="s-ml" lang="ml">{ml}</span></p>'

    day_en = "unchanged from" if dd == 0 else f"{'up' if dd > 0 else 'down'} {R(abs(dd))} from"
    full_ml = ["ജനുവരി", "ഫെബ്രുവരി", "മാർച്ച്", "ഏപ്രിൽ", "മേയ്", "ജൂൺ", "ജൂലൈ", "ഓഗസ്റ്റ്", "സെപ്റ്റംബർ", "ഒക്ടോബർ", "നവംബർ", "ഡിസംബർ"]
    prev_ml = f"{full_ml[int(pd_[5:7]) - 1]} {int(pd_[8:10])}-ലെ {R(pv)}"
    day_ml = f"{prev_ml}-ൽ നിന്ന് മാറ്റമില്ല." if dd == 0 else f"{prev_ml}-നെ അപേക്ഷിച്ച് {R(abs(dd))} {'വർധിച്ചു' if dd > 0 else 'കുറഞ്ഞു'}."
    chg_en = "unchanged" if chg == 0 else f"{'up' if chg > 0 else 'down'} {R(abs(chg))} ({pct})"
    chg_ml = "മാറ്റമില്ല" if chg == 0 else f"{R(abs(chg))} {'കൂടുതൽ' if chg > 0 else 'കുറവ്'} ({pct})"
    return {
        "chart": both(
            f"30 days, per gram: high {B(R(hi[1]))} ({dm(hi[0], 'en')}) \u00b7 low {B(R(lo[1]))} ({dm(lo[0], 'en')}) \u00b7 7-day average {B(R(avg7))}",
            f"30 ദിവസം, ഗ്രാമിന്: ഏറ്റവും ഉയർന്ന വില {B(R(hi[1]))} ({dm(hi[0], 'ml')}) \u00b7 ഏറ്റവും കുറഞ്ഞ വില {B(R(lo[1]))} ({dm(lo[0], 'ml')}) \u00b7 7 ദിവസത്തെ ശരാശരി {B(R(avg7))}"),
        "day": both(
            f"Today {R(rate)} per gram, {day_en} {R(pv)} on {dm(pd_, 'en')} \u00b7 {ups} rises and {downs} falls in 30 days",
            f"ഇന്ന് ഒരു ഗ്രാമിന് {R(rate)} ആണ്. {day_ml} കഴിഞ്ഞ 30 ദിവസത്തിനിടെ {ups} ദിവസം വില ഉയർന്നു; {downs} ദിവസം വില കുറഞ്ഞു."),
        "calc": both(
            f"Example: 10 g with 10% making charge and 3% GST \u2248 {B(R(total))} (gold alone {R(gold)})",
            f"ഉദാഹരണം: 10 ഗ്രാം, 10% പണിക്കൂലിയും 3% ജിഎസ്ടിയും \u2248 {B(R(total))} (സ്വർണത്തിന്റെ വില മാത്രം {R(gold)})"),
        "ma": both(
            f"Since {dm(first[0], 'en')}: {B(chg_en)} per gram \u00b7 {R(da)} {'above' if rate >= avg30 else 'below'} the 30-day average",
            f"{dm(first[0], 'ml')} മുതൽ ഗ്രാമിന് {B(chg_ml)} \u00b7 30 ദിവസത്തെ ശരാശരിയേക്കാൾ {R(da)} {'മുകളിൽ' if rate >= avg30 else 'താഴെ'}"),
        "st": both(
            f"Today sits {B(f'{pos:.0f}%')} of the way from the 30-day low to the 30-day high",
            f"ഇന്നത്തെ വില 30 ദിവസത്തെ കുറഞ്ഞ വിലയിൽ നിന്ന് ഉയർന്ന വിലയിലേക്കുള്ള ദൂരത്തിന്റെ {B(f'{pos:.0f}%')} ആണ്"),
    }
