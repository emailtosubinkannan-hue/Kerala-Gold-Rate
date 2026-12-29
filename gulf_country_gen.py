"""One page per Gulf country for Gulf Malayalis: UAE, Saudi Arabia, Qatar, Kuwait, Oman, Bahrain (English and Malayalam).
Every page is built from that country's own saved shop rates (global.json and gulf_history.json), the world gold price
converted at the country's fixed currency peg, and facts that were checked at their official or published source.
Nothing is invented: when the data for a country is missing, its page is simply not written."""
import html
import json
import os
import re

import customs_calc
import extra_gen as eg
import gulf_gen as gg
import guides_ml_gen as gm
import pages_gen as pg

ROOT = os.path.dirname(os.path.abspath(__file__))
TOLA = 11.6638          # grams in one tola
OZ = 31.1035            # grams in one troy ounce

# Standard VAT per cent used to pre-fill the bill calculator (sources as in vat_en); the visitor can change it
VAT_PCT = {"AE": 5, "SA": 15, "QA": 0, "KW": 0, "OM": 5, "BH": 10}

# Facts below were read at the source named in "src" (checked December 2026). If a rule changes, edit it here.
COUNTRIES = [
    dict(code="AE", slug="uae-gold-rate-today.html", en="UAE", ml="യുഎഇ", cur="AED", dec=2, peg=3.6725,
         cn_en="dirham", cn_ml="ദിർഹം",
         cities_en="Abu Dhabi, Dubai, Sharjah, Ajman and Al Ain", cities_ml="അബുദാബി, ദുബായ്, ഷാർജ, അജ്മാൻ, അൽ ഐൻ",
         vat_en="The UAE charges 5% VAT. The Federal Tax Authority lists \"certain investment grade precious metals (e.g. gold, silver, of 99% purity)\" among supplies taxed at 0%. Ask the shop how VAT is shown on a jewellery invoice.",
         vat_ml="യുഎഇയിൽ 5% വാറ്റ് ഉണ്ട്. 99% ശുദ്ധിയുള്ള നിക്ഷേപ ഗ്രേഡ് സ്വർണം, വെള്ളി പോലുള്ള ചില വിലയേറിയ ലോഹങ്ങൾക്ക് 0% നിരക്കാണെന്ന് ഫെഡറൽ ടാക്സ് അതോറിറ്റി പറയുന്നു. ആഭരണ ബില്ലിൽ വാറ്റ് എങ്ങനെ കാണിക്കുന്നു എന്ന് കടയിൽ ചോദിക്കുക.",
         src=("UAE Federal Tax Authority, VAT FAQ", "https://tax.gov.ae/en/faq.aspx?keyword=What+sectors+will+be+zero+rated%3F"),
         other_en="Gold rate Dubai vs Kerala", other_slug=eg.DUBAI_SLUG),
    dict(code="SA", slug="saudi-gold-rate-today.html", en="Saudi Arabia", ml="സൗദി അറേബ്യ", cur="SAR", dec=2, peg=3.75,
         cn_en="riyal", cn_ml="റിയാൽ",
         cities_en="Riyadh, Jeddah, Dammam, Madinah and Makkah", cities_ml="റിയാദ്, ജിദ്ദ, ദമാം, മദീന, മക്ക",
         vat_en="Most supplies in Saudi Arabia are taxed at the standard VAT rate of 15%, according to the Zakat, Tax and Customs Authority. Ask the shop to show VAT separately on the invoice.",
         vat_ml="സൗദി അറേബ്യയിൽ മിക്ക വിൽപ്പനകൾക്കും 15% സ്റ്റാൻഡേർഡ് വാറ്റ് ബാധകമാണെന്ന് സകാത്ത്, ടാക്സ് ആൻഡ് കസ്റ്റംസ് അതോറിറ്റി (ZATCA) പറയുന്നു. ഇൻവോയ്സിൽ വാറ്റ് പ്രത്യേകം കാണിക്കാൻ കടയോട് ആവശ്യപ്പെടുക.",
         src=("ZATCA, Guideline for the Retail Sector under VAT", "https://zatca.gov.sa/en/HelpCenter/guidelines/Documents/Guideline-For-Retail-Sector-under-VAT-Provisions.pdf"),
         other_en=None, other_slug=None),
    dict(code="QA", slug="qatar-gold-rate-today.html", en="Qatar", ml="ഖത്തർ", cur="QAR", dec=2, peg=3.64,
         cn_en="riyal", cn_ml="റിയാൽ",
         cities_en="Doha", cities_ml="ദോഹ",
         vat_en="Qatar does not charge VAT at present, so a Qatari shop price has no VAT added. A GCC-wide VAT of about 5% has been expected for years but is not in force.",
         vat_ml="ഖത്തറിൽ നിലവിൽ വാറ്റ് ഇല്ല; അതുകൊണ്ട് ഖത്തറിലെ കടവിലയിൽ വാറ്റ് ചേർക്കപ്പെടുന്നില്ല. ജിസിസി തലത്തിൽ ഏകദേശം 5% വാറ്റ് വർഷങ്ങളായി പ്രതീക്ഷിക്കുന്നുണ്ടെങ്കിലും ഇതുവരെ നടപ്പായിട്ടില്ല.",
         src=("PwC Worldwide Tax Summaries, Qatar (reviewed 17 September 2026)", "https://taxsummaries.pwc.com/qatar/corporate/other-taxes"),
         other_en=None, other_slug=None),
    dict(code="KW", slug="kuwait-gold-rate-today.html", en="Kuwait", ml="കുവൈറ്റ്", cur="KWD", dec=3, peg=0.307,
         cn_en="dinar", cn_ml="ദിനാർ",
         cities_en="Kuwait City, Salmiya, Hawally and Fahaheel", cities_ml="കുവൈറ്റ് സിറ്റി, സാൽമിയ, ഹവല്ലി, ഫഹാഹീൽ",
         vat_en="Kuwait has no VAT in force. The GCC VAT agreement is still under discussion in its Parliament, so a Kuwaiti shop price has no VAT added.",
         vat_ml="കുവൈറ്റിൽ വാറ്റ് നിലവിലില്ല. ജിസിസി വാറ്റ് കരാർ ഇപ്പോഴും പാർലമെന്റിൽ ചർച്ചയിലാണ്; അതുകൊണ്ട് കുവൈറ്റിലെ കടവിലയിൽ വാറ്റ് ചേർക്കപ്പെടുന്നില്ല.",
         src=("PwC Worldwide Tax Summaries, Kuwait (reviewed 22 July 2026)", "https://taxsummaries.pwc.com/kuwait/corporate/other-taxes"),
         other_en=None, other_slug=None),
    dict(code="OM", slug="oman-gold-rate-today.html", en="Oman", ml="ഒമാൻ", cur="OMR", dec=3, peg=0.3845,
         cn_en="rial", cn_ml="റിയാൽ",
         cities_en="Muscat, Salalah, Sohar and Nizwa", cities_ml="മസ്കറ്റ്, സലാല, സൊഹാർ, നിസ്വ",
         vat_en="Oman charges 5% VAT on most goods and services. Investment gold, silver and platinum are zero-rated, but jewellery is a different thing, so ask the shop how VAT is shown on your invoice.",
         vat_ml="ഒമാനിൽ മിക്ക സാധനങ്ങൾക്കും സേവനങ്ങൾക്കും 5% വാറ്റ് ഉണ്ട്. നിക്ഷേപ സ്വർണം, വെള്ളി, പ്ലാറ്റിനം എന്നിവയ്ക്ക് 0% ആണെങ്കിലും ആഭരണം അതിൽ പെടണമെന്നില്ല; ബില്ലിൽ വാറ്റ് എങ്ങനെ കാണിക്കുന്നു എന്ന് കടയിൽ ചോദിക്കുക.",
         src=("CMS, The introduction of VAT in the Sultanate of Oman", "https://cms.law/en/omn/legal-updates/the-introduction-of-vat-in-the-sultanate-of-oman-a-brief-legal-guide"),
         other_en=None, other_slug=None),
    dict(code="BH", slug="bahrain-gold-rate-today.html", en="Bahrain", ml="ബഹ്റൈൻ", cur="BHD", dec=3, peg=0.376,
         cn_en="dinar", cn_ml="ദിനാർ",
         cities_en="Manama, Muharraq and Riffa", cities_ml="മനാമ, മുഹറഖ്, റിഫ",
         vat_en="Bahrain has charged a standard VAT of 10% since 1 January 2022, according to the Government portal. Some goods are zero-rated or exempt, so ask the shop how VAT is shown on a jewellery invoice.",
         vat_ml="ബഹ്റൈനിൽ 2022 ജനുവരി 1 മുതൽ 10% സ്റ്റാൻഡേർഡ് വാറ്റ് ആണെന്ന് സർക്കാർ പോർട്ടൽ പറയുന്നു. ചില സാധനങ്ങൾക്ക് 0% അല്ലെങ്കിൽ ഇളവ് ഉണ്ട്; ആഭരണ ബില്ലിൽ വാറ്റ് എങ്ങനെ കാണിക്കുന്നു എന്ന് കടയിൽ ചോദിക്കുക.",
         src=("Bahrain.bh, Value Added Tax (VAT) in the Kingdom of Bahrain", "https://www.bahrain.bh/wps/portal/en/!ut/p/z0/fYw9E8FAEIb_yjY3Q3Urhmh9FKFAyTVm4xYnsRduk_HzRadSPu8872OdPVgn1IUraYhCdc9HNz2N1hMsZkvEYrtf4XRXzPIsX4wxy-3Guv9CXwj359PNrTtHUX6rPZTSnFgMUhlbBb0xVEGuPj4Mlm0KwikBiYcgHSd9sKjBF9ek7EFjE87JYEd1y0Defzd6w6AjHfaP3xzEC5R0e1EQ21Tu-AEgDRvY"),
         other_en=None, other_slug=None),
]
LOC_ML = {'AE': 'യുഎഇയിൽ', 'SA': 'സൗദി അറേബ്യയിൽ', 'QA': 'ഖത്തറിൽ', 'KW': 'കുവൈറ്റിൽ', 'OM': 'ഒമാനിൽ', 'BH': 'ബഹ്റൈനിൽ'}   # Malayalam "in <country>" forms
BY_CODE = {c["code"]: c for c in COUNTRIES}


def esc(s):
    return html.escape(s, quote=True)


def _nd(v, dec):
    return f"{v:,.{dec}f}"


def _load(name):
    try:
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _karats(p):
    """24K and 22K come from the shop rates; 21K and 18K are worked out from the 24K rate (pure-gold share)."""
    l24 = p.get("24") or (p.get("22") or 0) * 24 / 22
    l22 = p.get("22") or l24 * 22 / 24
    if not l24:
        return None
    return {24: (l24, False), 22: (l22, "22" not in p), 21: (l24 * 21 / 24, True), 18: (l24 * 18 / 24, True)}


def _world(g, c):
    """The world gold price (USD per ounce) as 24K per gram in the country's currency, for the last ~30 days."""
    gold = (g or {}).get("gold") or {}
    ks = sorted(gold)[-31:]
    if len(ks) < 10:
        return None
    return [(k, float(gold[k]) / OZ * c["peg"]) for k in ks]


def _spark(pts, dec, lang="en", cur=""):
    """World gold price chart: grid, price scale, date labels, marked high / low / latest, and a tap-or-hover readout."""
    ml = lang == "ml"
    W, H, PL, PR, PT, PB = 640, 300, 10, 84, 34, 34
    vs = [v for _, v in pts]
    lo, hi = min(vs), max(vs)
    pad = (hi - lo) * 0.08 or 1
    ymin, ymax = lo - pad, hi + pad
    n = len(vs)
    X = lambda i: PL + i * (W - PL - PR) / (n - 1)
    Y = lambda v: PT + (ymax - v) / (ymax - ymin) * (H - PT - PB)
    xy = [(X(i), Y(v)) for i, v in enumerate(vs)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    area = f"{xy[0][0]:.1f},{H - PB} " + line + f" {xy[-1][0]:.1f},{H - PB}"
    out = [f'<svg id="wcs" viewBox="0 0 {W} {H}" role="img" tabindex="0" aria-label="{"അന്താരാഷ്ട്ര സ്വർണവില" if ml else "World gold price"} {cur}: '
           f'{"ഏറ്റവും ഉയർന്ന വില" if ml else "high"} {_nd(hi, dec)}, {"ഏറ്റവും കുറഞ്ഞ വില" if ml else "low"} {_nd(lo, dec)}, {"ഇപ്പോൾ" if ml else "latest"} {_nd(vs[-1], dec)}">',
           '<defs><linearGradient id="wcg" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="var(--lc)" stop-opacity=".42"/>'
           '<stop offset="100%" stop-color="var(--lc)" stop-opacity="0"/></linearGradient></defs>']
    for k in range(5):
        v = ymin + (ymax - ymin) * k / 4
        y = Y(v)
        out.append(f'<line x1="{PL}" x2="{W - PR + 6}" y1="{y:.1f}" y2="{y:.1f}" class="lc-g"/>'
                   f'<text x="{W - 2}" y="{y + 5:.1f}" text-anchor="end" class="lc-t">{_nd(v, 0 if hi > 200 else dec)}</text>')
    for i, anc in ((0, "start"), (n // 2, "middle"), (n - 1, "end")):
        out.append(f'<text x="{X(i) if i != n - 1 else W - PR:.1f}" y="{H - 8}" text-anchor="{anc}" class="lc-t">{pg.dlabel(pts[i][0], lang)}</text>')
    out.append(f'<polygon points="{area}" fill="url(#wcg)"/><polyline points="{line}" class="lc-ln" pathLength="1" style="stroke-dasharray:none"/>')
    ih, il = vs.index(hi), vs.index(lo)
    def mark(i, text, above):
        x, y = xy[i]
        anc = "start" if x < 150 else ("end" if x > W - PR - 150 else "middle")
        ty = y - 12 if above else y + 24
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" class="lc-dot"/>'
                f'<text x="{x:.1f}" y="{ty:.1f}" text-anchor="{anc}" class="lc-m">{text}</text>')
    out.append(mark(ih, f'{"ഏറ്റവും ഉയർന്ന വില" if ml else "High"} {_nd(hi, dec)}', True))
    if il != ih:
        out.append(mark(il, f'{"ഏറ്റവും കുറഞ്ഞ വില" if ml else "Low"} {_nd(lo, dec)}', False))
    lx, ly = xy[-1]
    if n - 1 not in (ih, il):
        out.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" class="lc-dot"/>'
                   f'<text x="{lx:.1f}" y="{ly - 12:.1f}" text-anchor="end" class="lc-m">{"ഇപ്പോൾ" if ml else "Latest"} {_nd(vs[-1], dec)}</text>')
    out.append(f'<line id="wcv" y1="{PT}" y2="{H - PB}" class="lc-cv" style="opacity:0"/><circle id="wcc" r="6" class="lc-dot" style="display:none"/></svg>')
    rd = [[pg.dlabel(d, lang), _nd(v, dec), f"{(v - vs[0]) / vs[0] * 100:+.1f}%".replace("-", "−")] for d, v in pts]
    first = pg.dlabel(pts[0][0], lang)
    meta = json.dumps({"p": rd, "x": [round(x, 1) for x, _ in xy], "y": [round(y, 1) for _, y in xy], "W": W, "H": H, "cur": cur,
                       "vs": ("ആദ്യ ദിവസത്തേക്കാൾ" if ml else "vs first day")}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    js = ('(function(){var D=' + meta + ',s=document.getElementById("wcs"),t=document.getElementById("wcb"),c=document.getElementById("wcc"),v=document.getElementById("wcv"),w=s.parentNode,n=D.p.length,sel=n-1;'
          'function show(i,on){sel=i;var x=D.x[i],y=D.y[i],p=D.p[i];c.style.display="";c.setAttribute("cx",x);c.setAttribute("cy",y);v.setAttribute("x1",x);v.setAttribute("x2",x);v.style.opacity=on?1:0;'
          't.hidden=!on;if(!on)return;t.innerHTML="<b></b><span></span><span></span>";t.firstChild.textContent=p[0];t.children[1].innerHTML="<i></i>";t.children[1].firstChild.textContent=p[1]+" "+D.cur;t.lastChild.textContent=p[2]+" "+D.vs;'
          'var sx=w.clientWidth/D.W,sy=w.clientHeight/D.H,px=x*sx,py=y*sy,h=t.offsetHeight;if(px<w.clientWidth/2){t.style.left=(px+14)+"px";t.style.transform="none"}else{t.style.left=(px-14)+"px";t.style.transform="translateX(-100%)"}'
          't.style.top=Math.min(Math.max(py-h/2,0),Math.max(0,w.clientHeight-h))+"px"}'
          'function at(e){var r=s.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*D.W,b=0,d=1e9,i;for(i=0;i<n;i++){var q=Math.abs(D.x[i]-x);if(q<d){d=q;b=i}}show(b,true)}'
          's.addEventListener("pointermove",at);s.addEventListener("pointerdown",at);s.addEventListener("pointerleave",function(){show(n-1,false)});'
          's.addEventListener("keydown",function(e){if(e.key==="ArrowLeft"){show(Math.max(0,sel-1),true);e.preventDefault()}else if(e.key==="ArrowRight"){show(Math.min(n-1,sel+1),true);e.preventDefault()}});'
          'show(n-1,false)})();')
    return f'<div class="lc"><div class="lc-wrap">{"".join(out)}<div class="lc-tip" id="wcb" hidden></div></div></div><script>{js}</script>'


def _bill(c, lang, kt, inr_per_unit):
    """Jewellery bill estimate in the country's currency and rupees."""
    ml = lang == "ml"
    cur, dec, vat = c["cur"], c["dec"], VAT_PCT[c["code"]]
    t = (dict(h="ആഭരണ ബിൽ കാൽക്കുലേറ്റർ", sub="തൂക്കവും കാരറ്റും പണിക്കൂലിയും നൽകൂ.", g="തൂക്കം (ഗ്രാം)", k="കാരറ്റ്", mt="പണിക്കൂലി രീതി", pg=f"ഗ്രാമിന് ({cur})", pc="ശതമാനം (%)",
              mv="പണിക്കൂലി", v="വാറ്റ് (%)", gv="സ്വർണവില", mc="പണിക്കൂലി", va="വാറ്റ്", tot="ആകെ",
              note="ഏകദേശ കണക്ക്. കല്ലുകളുടെ വിലയും ഓഫറുകളും ഇതിൽ ഇല്ല. കടയുടെ ബിൽ നോക്കി ഉറപ്പാക്കൂ.") if ml else
         dict(h="Jewellery bill calculator", sub="Enter the weight, karat and the shop's making charge.", g="Weight (g)", k="Karat", mt="Making charge quoted", pg=f"Per gram ({cur})", pc="Percent (%)",
              mv="Making charge", v="VAT (%)", gv="Gold value", mc="Making charge", va="VAT", tot="Total bill",
              note="Estimate only. Stones and offers are not included. Check how your shop charges VAT on the invoice."))
    opts = "".join(f'<option value="{kt[k][0]:.6f}"{" selected" if k == 22 else ""}>{k}K</option>' for k in (24, 22, 21, 18))
    out = lambda i, label, cls="": f'<div{cls}><span>{label}</span><b id="{i}">–</b></div>'
    js = ('(function(){var $=function(i){return document.getElementById(i)},C="%s",D=%d,R=%.6f;'
          'function m(v){return C+" "+v.toLocaleString("en-US",{minimumFractionDigits:D,maximumFractionDigits:D})}'
          'function c(){var g=Math.max(0,+$("jb-g").value||0),r=+$("jb-k").value,x=Math.max(0,+$("jb-m").value||0),p=Math.max(0,+$("jb-v").value||0),'
          'gv=g*r,mk=$("jb-t").value==="g"?g*x:gv*x/100,va=(gv+mk)*p/100,t=gv+mk+va;'
          '$("jb-gv").textContent=m(gv);$("jb-mc").textContent=m(mk);$("jb-va").textContent=m(va);'
          '$("jb-tot").textContent=m(t)+" ≈ ₹"+Math.round(t*R).toLocaleString("en-IN")}'
          '["jb-g","jb-k","jb-t","jb-m","jb-v"].forEach(function(i){$(i).addEventListener("input",c)});c()})();') % (cur, dec, inr_per_unit)
    return (f'<section class="cc" id="jewellery-calc"><h2>{t["h"]}</h2><p class="small">{t["sub"]}</p>\n<div class="cc-f">'
            f'<label>{t["g"]}<input id="jb-g" type="number" inputmode="decimal" min="0" step="0.1" value="8"></label>'
            f'<label>{t["k"]}<select id="jb-k">{opts}</select></label>'
            f'<label>{t["mt"]}<select id="jb-t"><option value="p">{t["pc"]}</option><option value="g">{t["pg"]}</option></select></label>'
            f'<label>{t["mv"]}<input id="jb-m" type="number" inputmode="decimal" min="0" step="0.5" placeholder="0"></label>'
            f'<label>{t["v"]}<input id="jb-v" type="number" inputmode="decimal" min="0" step="0.5" value="{vat}"></label></div>\n'
            f'<div class="cc-o" aria-live="polite">{out("jb-gv", t["gv"])}{out("jb-mc", t["mc"])}{out("jb-va", t["va"])}{out("jb-tot", t["tot"], ' class="cc-t"')}</div>\n'
            f'<p class="small">{t["note"]}</p><script>{js}</script></section>')


def _build(c, lang, base, rate, date, updated, calc, g, hist):
    ml = lang == "ml"
    code, cur, dec, peg = c["code"], c["cur"], c["dec"], c["peg"]
    row = next((x for x in calc["rows"] if x["code"] == code), None)
    p = ((g.get("gulf") or {}).get("r") or {}).get(code)
    if not row or not p:
        return None
    usd, fk = calc["usd"], calc["fk"]
    kt = _karats(p)
    to_inr = lambda v: v * usd / peg
    gd = pg.dlabel(calc["gdate"], lang) if calc["gdate"] else ("ഏറ്റവും പുതിയ അപ്ഡേറ്റ്" if ml else "the latest update")
    kd = pg.dlabel(date, lang)
    nm = c["ml"] if ml else c["en"]
    loc = LOC_ML[code]
    locx = loc[:-1] + "ലെ"
    l22, l24 = kt[22][0], kt[24][0]
    inr22 = to_inr(l22)
    diff8 = (rate - inr22) * 8
    cheaper = diff8 >= 0
    pct = abs(rate - inr22) / rate * 100
    cities = c["cities_ml"] if ml else c["cities_en"]
    vat = c["vat_ml"] if ml else c["vat_en"]
    src_t, src_u = c["src"]

    # ---- rate table: karat x (gram, pavan, tola)
    def cell(v):
        return (f'<span style="white-space:nowrap">{_nd(v, dec)}</span><br>'
                f'<small style="white-space:nowrap">₹{pg.inr(to_inr(v))}</small>')
    trs = []
    for label, grams in ((("1 ഗ്രാം", 1), ("1 പവൻ", 8), ("10 ഗ്രാം", 10), ("1 തോല", TOLA)) if ml else (("1 g", 1), ("8 g", 8), ("10 g", 10), ("1 tola", TOLA))):
        tds = "".join(f"<td>{cell(kt[k][0] * grams)}</td>" for k in (24, 22, 21, 18))
        trs.append(f'<tr><td style="white-space:nowrap"><b>{label}</b></td>{tds}</tr>')
    th = ["തൂക്കം" if ml else "Weight"] + [f"{k}K" + ("*" if kt[k][1] else "") for k in (24, 22, 21, 18)]
    t_rates = eg._table(trs, th, "sm m")

    # ---- the country's own saved shop-rate record
    days = sorted(d for d in hist if hist[d].get(code))[-14:]
    hrows = []
    for i, d in enumerate(days):
        q = hist[d][code]
        v22 = q.get("22") or (q.get("24") or 0) * 22 / 24
        pv = None
        if i > 0:
            pq = hist[days[i - 1]][code]
            pv = pq.get("22") or (pq.get("24") or 0) * 22 / 24
        ch = ""
        if pv:
            dv = v22 - pv
            ch = "—" if abs(dv) < 10 ** -(dec + 1) else (("▲ +" if dv > 0 else "▼ −") + _nd(abs(dv), dec))
        hrows.append(f"<tr><td>{pg.dlabel(d, lang)}</td><td>{cur} {_nd(v22, dec)}</td><td>₹{pg.inr(to_inr(v22))}</td><td>{ch or '—'}</td></tr>")
    hrows.reverse()
    hh = (["തീയതി", f"22K ({cur})", "22K ₹ ഗ്രാമിന്", "മാറ്റം"] if ml else ["Date", f"22K ({cur})", "22K in ₹ per gram", "Change"])
    first = pg.dlabel(days[0], lang) if days else gd
    if ml:
        hist_note = (f"ഈ രാജ്യത്തെ ജ്വല്ലറി നിരക്ക് ഞങ്ങൾ {first} മുതൽ ദിവസവും സൂക്ഷിക്കുന്നു; ഓരോ ദിവസവും ഒരു വരി കൂടി ചേരും. "
                     "ഒരു ദിവസത്തെ നിരക്ക് വായിക്കാൻ കഴിയാതെ പോയാൽ ആ ദിവസം വിട്ടുപോകും; ഒന്നും ഊഹിച്ച് ചേർക്കില്ല.")
    else:
        hist_note = (f"We have saved this country's shop rate every day since {first}, and each new day adds a row. "
                     "If a day's rate could not be read, that day is left out; nothing is filled in by guesswork.")
    t_hist = eg._table(hrows, hh, "sm m") if hrows else ""

    # ---- world price converted at the peg (30 days)
    wp = _world(g, c)
    if wp:
        a, b = wp[0][1], wp[-1][1]
        wchg = (b - a) / a * 100
        hi = max(wp, key=lambda x: x[1])
        lo = min(wp, key=lambda x: x[1])
        spark = _spark(wp, dec, lang, cur)
        if ml:
            wtxt = (f"അന്താരാഷ്ട്ര സ്വർണവില {cur}-ൽ (24K, ഗ്രാമിന്): {pg.dlabel(wp[0][0], 'ml')}-ന് {_nd(a, dec)} → {pg.dlabel(wp[-1][0], 'ml')}-ന് {_nd(b, dec)} "
                    f"({'+' if wchg >= 0 else '−'}{abs(wchg):.1f}%). ഏറ്റവും ഉയർന്ന വില {_nd(hi[1], dec)} ({pg.dlabel(hi[0], 'ml')}), ഏറ്റവും കുറഞ്ഞ വില {_nd(lo[1], dec)} ({pg.dlabel(lo[0], 'ml')}).")
            wnote = f"ഇത് അന്താരാഷ്ട്ര സ്വർണവില ({cur} ഒരു യുഎസ് ഡോളറിന് {peg:g} എന്ന സ്ഥിര നിരക്കിൽ) മാറ്റിയതാണ്, കടയിലെ വിലയല്ല. കടകൾ ഇതിന് മുകളിൽ അവരുടെ മാർജിൻ ചേർക്കുന്നതിനാൽ കടവില ഇതിൽ നിന്ന് വ്യത്യസ്തമാണ്."
        else:
            wtxt = (f"World gold price in {cur} (24K, per gram): {_nd(a, dec)} on {pg.dlabel(wp[0][0], 'en')} to {_nd(b, dec)} on {pg.dlabel(wp[-1][0], 'en')} "
                    f"({'+' if wchg >= 0 else '−'}{abs(wchg):.1f}%). High {_nd(hi[1], dec)} ({pg.dlabel(hi[0], 'en')}), low {_nd(lo[1], dec)} ({pg.dlabel(lo[0], 'en')}).")
            wnote = (f"This is the world gold price converted at the fixed rate of {peg:g} {cur} to the US dollar. It is not a shop price: shops add their own margin, "
                     "so the shop rate above will differ from it.")
        w_html = f'<div class="wp">{spark}<p>{wtxt}</p></div><p class="small">{wnote}</p>'
    else:
        w_html = ""

    # ---- text
    t24 = f"{cur} {_nd(l24, dec)}"
    t22 = f"{cur} {_nd(l22, dec)}"
    if ml:
        titles = {
            "AE": f"യുഎഇ സ്വർണവില ഇന്ന്: 22K, 24K ദിർഹത്തിലും ₹-ലും | ദുബായ്",
            "SA": f"സൗദി സ്വർണവില ഇന്ന്: 22K, 24K റിയാലിലും ₹-ലും | റിയാദ്",
            "QA": f"ഖത്തർ സ്വർണവില ഇന്ന്: 22K, 24K റിയാലിലും ₹-ലും | ദോഹ",
            "KW": f"കുവൈറ്റ് സ്വർണവില ഇന്ന്: 22K, 24K ദിനാറിലും ₹-ലും",
            "OM": f"ഒമാൻ സ്വർണവില ഇന്ന്: 22K, 24K റിയാലിലും ₹-ലും | മസ്കറ്റ്",
            "BH": f"ബഹ്റൈൻ സ്വർണവില ഇന്ന്: 22K, 24K ദിനാറിലും ₹-ലും | മനാമ"}
        title = titles[code]
        desc = (f"{loc} ഇന്ന് 22K സ്വർണം ഗ്രാമിന് {t22}, 24K {t24}; ഏകദേശം ₹{pg.inr(inr22 * 8)} (പവൻ). കേരളത്തിൽ ₹{pg.inr(rate * 8)}. "
                f"30 ദിവസത്തെ ചലനവും.")
        h1 = f"{nm} സ്വർണവില ഇന്ന്"
        short = (f"{nm} 22K പവന് ഏകദേശം ₹{pg.inr(inr22 * 8)}; കേരളത്തിൽ ₹{pg.inr(rate * 8)}. "
                 f"സ്വർണവില മാത്രം നോക്കിയാൽ ഏകദേശം ₹{pg.inr(abs(diff8))} ({pct:.1f}%) {'കുറവ്' if cheaper else 'കൂടുതൽ'}.")
        rk1, rk2 = f"{nm} 22K ഗ്രാമിന്", "കേരളം 22K ഗ്രാമിന്"
        hero_note = "സ്വർണത്തിന്റെ വില മാത്രം: പണിക്കൂലി, വാറ്റ്, ജിഎസ്ടി, തീരുവ എന്നിവ അധികമാണ്."
        h_rates, n_rates = f"{nm}: കാരറ്റ് അനുസരിച്ച് ഇന്നത്തെ വില", (f"തുക {cur}-ൽ, താഴെ രൂപയിൽ. * = കണക്കാക്കിയത്. 1 തോല = 11.66 ഗ്രാം. ജ്വല്ലറി നിരക്ക് ({esc(gd)}); ₹ കണക്ക് ഒരു ഡോളറിന് ₹{usd:.2f} എന്ന നിരക്കിൽ. "
                                                                  "21K, 18K എന്നിവ 24K നിരക്കിൽ നിന്ന് കണക്കാക്കിയതാണ്. പണിക്കൂലിയും നികുതിയും ഉൾപ്പെടുന്നില്ല.")
        h_kerala = f"{nm} vs കേരളം"
        kerala_txt = (f"{gd}-ന് {locx} 22K ഗ്രാമിന് {t22} ആണ്, ഏകദേശം ₹{pg.inr(inr22)}. {kd}-ലെ കേരള നിരക്ക് ഗ്രാമിന് ₹{pg.inr(rate)}. "
                      f"പവന് ഏകദേശം ₹{pg.inr(abs(diff8))} ({pct:.1f}%) {'കുറവ്' if cheaper else 'കൂടുതൽ'}. ഇതിൽ ഇറക്കുമതി തീരുവ, ജിഎസ്ടി, പണിക്കൂലി എന്നിവ ഇല്ല; "
                      "കേരള വിലയിൽ ഇന്ത്യയുടെ ഇറക്കുമതി തീരുവ ഉൾപ്പെട്ടിരിക്കുന്നു.")
        h_hist, h_world = f"{nm}: ദിവസേനയുള്ള ജ്വല്ലറി നിരക്ക്", f"അന്താരാഷ്ട്ര സ്വർണവില {cur}-ൽ: 30 ദിവസം"
        h_local = f"{loc} വാങ്ങും മുമ്പ്"
        local = [("വാറ്റ്:", vat),
                 ("നഗരങ്ങൾ:", f"ഈ പേജ് {locx} ഒരു റഫറൻസ് ജ്വല്ലറി നിരക്കാണ്. {cities} എന്നിവിടങ്ങളിലെ ഓരോ കടയും അവരുടെ സ്വന്തം വിലയും പണിക്കൂലിയും നിശ്ചയിക്കുന്നു."),
                 ("തോല:", f"ഒരു തോല 11.66 ഗ്രാമാണ്. ഇന്നത്തെ 22K തോല വില {cur} {_nd(l22 * TOLA, dec)} (≈ ₹{pg.inr(inr22 * TOLA)}).")]
        h_faq = f"{nm} സ്വർണവിലയെക്കുറിച്ച് ചോദ്യങ്ങൾ"
        faqs = [
            (f"{loc} ഇന്ന് സ്വർണവില എത്രയാണ്?", f"{gd}-ന് 24K ഗ്രാമിന് {t24}, 22K {t22}, 21K {cur} {_nd(kt[21][0], dec)}, 18K {cur} {_nd(kt[18][0], dec)}."),
            (f"{nm} സ്വർണവില ഇന്ത്യൻ രൂപയിൽ എത്രയാണ്?", f"22K ഗ്രാമിന് ഏകദേശം ₹{pg.inr(inr22)}, പവന് (8 ഗ്രാം) ഏകദേശം ₹{pg.inr(inr22 * 8)} (ഒരു ഡോളറിന് ₹{usd:.2f} എന്ന നിരക്കിൽ)."),
            (f"{loc} സ്വർണം കേരളത്തേക്കാൾ വിലകുറവാണോ?", f"{gd}-ന് 22K പവന് ഏകദേശം ₹{pg.inr(abs(diff8))} ({pct:.1f}%) {'കുറവാണ്' if cheaper else 'കൂടുതലാണ്'}. ഇത് സ്വർണത്തിന്റെ വില മാത്രമാണ്; നികുതി, പണിക്കൂലി, കസ്റ്റംസ് എന്നിവ കൂടി നോക്കണം."),
            (f"{loc} 24K സ്വർണം ഒരു ഗ്രാമിന് എത്രയാണ്?", f"{gd}-ന് 24K ഗ്രാമിന് {t24}, ഏകദേശം ₹{pg.inr(to_inr(l24))}."),
            (f"{loc} 10 ഗ്രാം 22K സ്വർണത്തിന് എത്ര?", f"{gd}-ന് {cur} {_nd(l22 * 10, dec)}, ഏകദേശം ₹{pg.inr(inr22 * 10)}. പണിക്കൂലിയും നികുതിയും പുറമേ."),
            (f"{loc} ഒരു തോല സ്വർണത്തിന് എത്ര?", f"22K ഒരു തോല (11.66 ഗ്രാം) {cur} {_nd(l22 * TOLA, dec)}, 24K {cur} {_nd(l24 * TOLA, dec)}."),
        ]
        crumb = f"{nm} സ്വർണവില"
        back = f'<a href="gulf-gold-rate-today.html">ഗൾഫ് സ്വർണവില</a>'
        others = " · ".join(f'<a href="{x["slug"]}">{x["ml"]}</a>' for x in COUNTRIES if x["code"] != code)
        links = f'<p class="small">{back} · {others} · <a href="./">കേരള സ്വർണവില ഇന്ന്</a>. വില ഏകദേശമാണ്.</p>'
        cta = '<div class="box"><a class="btn" href="./">ഇന്നത്തെ കേരള സ്വർണവില</a><p class="small">കേരളത്തിലെ 22K, 24K, 18K വിലയും കാൽക്കുലേറ്ററും.</p></div>'
        src_lbl = "ഉറവിടം"
        h_cust = "നാട്ടിലേക്ക് സ്വർണം കൊണ്ടുവരുമ്പോൾ"
    else:
        titles = {
            "AE": "UAE Gold Rate Today: 22K, 24K in AED and ₹ | Dubai",
            "SA": "Saudi Gold Rate Today: 22K, 24K in SAR and ₹ | Riyadh",
            "QA": "Qatar Gold Rate Today: 22K, 24K in QAR and ₹ | Doha",
            "KW": "Kuwait Gold Rate Today: 22K, 24K in KWD and ₹",
            "OM": "Oman Gold Rate Today: 22K, 24K in OMR and ₹ | Muscat",
            "BH": "Bahrain Gold Rate Today: 22K, 24K in BHD and ₹ | Manama"}
        title = titles[code]
        desc = (f"{nm} gold rate today: 22K {t22} per gram, 24K {t24}; about ₹{pg.inr(inr22 * 8)} per pavan vs ₹{pg.inr(rate * 8)} in Kerala. "
                "Daily record and 30-day world price.")
        h1 = f"{nm} Gold Rate Today"
        short = (f"{nm} 22K is about ₹{pg.inr(inr22 * 8)} per pavan against ₹{pg.inr(rate * 8)} in Kerala: "
                 f"about ₹{pg.inr(abs(diff8))} ({pct:.1f}%) {'cheaper' if cheaper else 'costlier'}.")
        rk1, rk2 = f"{nm} 22K per gram", "Kerala 22K per gram"
        hero_note = "Gold value only. Making charges, VAT, GST and duties are extra."
        h_rates, n_rates = f"{nm} gold rate by karat, today", (f"Amounts in {cur}, rupees below. * means calculated. 8 g is 1 pavan; 1 tola = 11.66 g. Shop rates ({esc(gd)}); rupee amounts at ₹{usd:.2f} to the US dollar. 21K and 18K are worked out from the 24K rate"
                                                                  f"{', and 22K from the 24K rate' if kt[22][1] else ''}. Making charges and taxes are not included.")
        h_kerala = f"{nm} against Kerala"
        kerala_txt = (f"On {gd}, 22K gold in {nm} is {t22} per gram, about ₹{pg.inr(inr22)}. Kerala's rate on {kd} is ₹{pg.inr(rate)} per gram. "
                      f"That makes the gold about ₹{pg.inr(abs(diff8))} per pavan ({pct:.1f}%) {'cheaper' if cheaper else 'costlier'} in {nm}. "
                      "This leaves out import duty, GST and making charges: Kerala's price includes India's import duty on gold, which Gulf shop rates do not.")
        h_hist, h_world = f"{nm}: the shop rate, day by day", f"World gold price in {cur}: last 30 days"
        h_local = f"Buying gold in {nm}: what to know"
        local = [("VAT.", vat),
                 ("Cities.", f"This page gives one reference shop rate for {nm}. Jewellers in {cities} each set their own price and making charge, so compare at the counter."),
                 ("Tola.", f"One tola is 11.66 g. Today's 22K tola price is {cur} {_nd(l22 * TOLA, dec)} (about ₹{pg.inr(inr22 * TOLA)}).")]
        h_faq = f"Questions about gold in {nm}"
        faqs = [
            (f"What is the gold rate in {nm} today?", f"On {gd}: 24K {t24} per gram, 22K {t22}, 21K {cur} {_nd(kt[21][0], dec)}, 18K {cur} {_nd(kt[18][0], dec)}. 21K and 18K are worked out from the 24K rate."),
            (f"What is the {nm} gold rate in Indian rupees?", f"22K is about ₹{pg.inr(inr22)} per gram and ₹{pg.inr(inr22 * 8)} per pavan (8 g), at ₹{usd:.2f} to the US dollar. 24K is about ₹{pg.inr(to_inr(l24))} per gram."),
            (f"Is gold cheaper in {nm} than in Kerala?", f"On {gd} the 22K rate in {nm} is about ₹{pg.inr(abs(diff8))} per pavan ({pct:.1f}%) {'cheaper' if cheaper else 'costlier'} than Kerala's. That compares the gold only; making charges, taxes and Indian customs duty on gold brought home change the real cost."),
            (f"What is the 24K gold price per gram in {'Dubai' if code == 'AE' else nm} today?", f"On {gd} the reference shop rate is {t24} per gram, about ₹{pg.inr(to_inr(l24))}." + (" It is one rate for the UAE; Dubai shops add their own making charge." if code == 'AE' else "")),
            (f"How much is 10 grams of 22K gold in {nm}?", f"On {gd}: {cur} {_nd(l22 * 10, dec)}, about ₹{pg.inr(inr22 * 10)}, before making charge and tax."),
            (f"How much is one tola of gold in {nm}?", f"One tola is 11.66 g. In {nm}, 22K is {cur} {_nd(l22 * TOLA, dec)} per tola and 24K is {cur} {_nd(l24 * TOLA, dec)}."),
            (f"Is there VAT on gold in {nm}?", vat),
        ]
        crumb = f"{nm} gold rate today"
        back = '<a href="gulf-gold-rate-today.html">Gulf gold rate today</a>'
        others = " · ".join(f'<a href="{x["slug"]}">{x["en"]}</a>' for x in COUNTRIES if x["code"] != code)
        dub = f' · <a href="{c["other_slug"]}">{c["other_en"]}</a>' if c.get("other_slug") else ""
        links = f'<p class="small">{back} · {others}{dub} · <a href="./">Kerala gold rate today</a>. Rates are indicative.</p>'
        cta = '<div class="box"><a class="btn" href="./">Kerala gold rate today</a><p class="small">22K, 24K and 18K rates, charts and the bill calculator.</p></div>'
        src_lbl = "Source"
        h_cust = "Bringing gold home to Kerala"

    node, faq_html = eg._faq(faqs)
    pre = "../" if ml else ""
    crumb_home = f'<p class="crumb"><a href="./">{"ഹോം" if ml else "Home"}</a> › <a href="gulf-gold-rate-today.html">{"ഗൾഫ് സ്വർണവില" if ml else "Gulf gold rate"}</a> › {crumb}</p>'
    local_html = "".join(f"<li><strong>{a}</strong> {esc(b)}</li>" for a, b in local)
    src_html = f'<p class="small">{src_lbl}: <a href="{src_u}" rel="noopener" target="_blank">{esc(src_t)}</a></p>'
    hero = (f'<section class="phero"><span class="gems" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></span><div class="phero-in">\n'
            f'<h1><img class="gfl" src="/flags/{code.lower()}.webp" width="34" height="26" alt="{esc(c["en"])} flag">{h1}</h1>\n<p class="lead">{esc(short)}</p>\n{pg.stamp_gulf_html(updated, lang, calc["gdate"], calc["src"], fk, usd)}\n'
            f'<div class="rate-card"><div><span class="rk">{rk1}</span><span class="rv">{cur} {_nd(l22, dec)}</span></div>'
            f'<div><span class="rk">{rk2}</span><span class="rv">₹{pg.inr(rate)}</span></div></div>\n<p class="small">{hero_note}</p>\n</div></section>\n')
    cust_intro = ("ഒരു വർഷത്തിലധികം വിദേശത്ത് താമസിച്ചവർക്ക് സ്ത്രീകൾക്ക് 40 ഗ്രാം, പുരുഷന്മാർക്ക് 20 ഗ്രാം വരെ ആഭരണങ്ങൾ തീരുവയില്ലാതെ കൊണ്ടുവരാം. അധികമുള്ളത് വെളിപ്പെടുത്തി തീരുവ അടയ്ക്കണം. താഴെ കണക്കാക്കി നോക്കൂ."
                  if ml else "Indian travellers who have lived abroad for more than a year can bring 40 g of jewellery (women) or 20 g (men) without duty; anything above must be declared and duty paid. Work it out below.")
    main = (f"{crumb_home}\n"
            f"<h2>{h_rates}</h2>{t_rates}<p class=\"small\">{n_rates}</p>\n"
            f"{gg._compare_card(lang, calc['rows'], rate, usd, fk, gd, pre=cur)}\n"
            f"{_bill(c, lang, kt, to_inr(1))}\n"
            f"{cta}\n"
            f"<h2>{h_kerala}</h2><p>{esc(kerala_txt)}</p>\n"
            f"{gg._notify_card(lang, calc['rows'], pre=code)}\n"
            f"<h2>{h_hist}</h2>{t_hist}<p class=\"small\">{hist_note}</p>\n"
            + (f"<h2>{h_world}</h2>{w_html}\n" if w_html else "")
            + f"<h2>{h_local}</h2><ul class=\"list\">{local_html}</ul>{src_html}\n"
            + f"<h2>{h_cust}</h2><p>{cust_intro}</p>\n{customs_calc.build(lang, rate)}\n"
            + f'<h2>{h_faq}</h2>\n<div class="faq">{faq_html}</div>\n{links}')
    page = (gm._page(base, c["slug"], title, desc, updated, [node], crumb, main) if ml
            else eg._page(base, c["slug"], title, desc, updated, [node], crumb, main, alt=base + "ml/" + c["slug"]))
    page = page.replace('<main class="page">', hero + '<main class="page">', 1)
    return gg._finish(page, ml)


def hub_cards(lang, rows):
    """Four clickable country cards (flag, name, today's 22K rate) for the Gulf hub page."""
    ml = lang == "ml"
    out = []
    for c in COUNTRIES:
        x = next((r for r in rows if r["code"] == c["code"]), None)
        if not x:
            continue
        flag = gg.CUR_NAME[c["cur"]][0]
        out.append(f'<a class="cn4" href="{c["slug"]}"><span>{flag} {c["ml"] if ml else c["en"]}</span>'
                   f'<b>{c["cur"]} {_nd(x["l22"], c["dec"])}</b><small>{"22K ഗ്രാമിന്" if ml else "22K per gram"}</small></a>')
    h = "രാജ്യം തിരഞ്ഞെടുക്കൂ: സ്വർണവില ഇന്ന്" if ml else "Gold rate by country"
    return f'<section class="cn4s" aria-label="{h}"><h2>{h}</h2><div class="cn4g">{"".join(out)}</div></section>'


def all_pages(base, rate, date, updated, g):
    calc = gg._calc(rate, g)
    if not calc:
        return {}
    hist = _load("gulf_history.json")
    out = {}
    for c in COUNTRIES:
        en = _build(c, "en", base, rate, date, updated, calc, g, hist)
        mlp = _build(c, "ml", base, rate, date, updated, calc, g, hist)
        if en and mlp:
            out[c["slug"]] = en
            out["ml/" + c["slug"]] = mlp
    return out
