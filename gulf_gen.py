"""Dedicated Gulf page for Gulf Malayalis: gulf-gold-rate-today.html (English) and ml/gulf-gold-rate-today.html (Malayalam).
Built from the saved Gulf shop rates and USD/INR in global.json plus today's Kerala rate. Nothing is invented:
if the Gulf data is missing the pages are simply not written."""
import re
import ratecalc as rc
import html
import json

import customs_calc
import extra_gen as eg
import guides_ml_gen as gm
import pages_gen as pg

SLUG = "gulf-gold-rate-today.html"
SOURCE_KT = "https://www.khaleejtimes.com/uae/how-much-gold-jewellery-can-nris-uae-take-to-india"
CUR_ML = {"AE": "യുഎഇ (ദുബായ്)", "SA": "സൗദി അറേബ്യ", "QA": "ഖത്തർ", "KW": "കുവൈറ്റ്", "OM": "ഒമാൻ", "BH": "ബഹ്റൈൻ"}
CUR_EN = {"AE": "UAE (Dubai)", "SA": "Saudi Arabia", "QA": "Qatar", "KW": "Kuwait", "OM": "Oman", "BH": "Bahrain"}


def esc(s):
    return html.escape(s, quote=True)


def _calc(rate, g):
    gulf = (g or {}).get("gulf") or {}
    r = gulf.get("r") or {}
    fx = (g or {}).get("usdinr") or {}
    if not r.get("AE") or not fx:
        return None
    fk = sorted(fx)[-1]
    usd = float(fx[fk])
    rows = []
    for code, name, cur, peg, dec in eg.GULF:
        p = r.get(code)
        if not p:
            continue
        l22 = p.get("22") or (p.get("24") or 0) * 22 / 24
        l24 = p.get("24") or (p.get("22") or 0) * 24 / 22
        if not l22:
            continue
        inr_g = l22 * usd / peg
        rows.append({"code": code, "cur": cur, "peg": peg, "dec": dec, "l22": l22, "l24": l24, "inr": inr_g, "diff": rate - inr_g})
    if not any(x["code"] == "AE" for x in rows):
        return None
    return {"rows": rows, "usd": usd, "fk": fk, "gdate": gulf.get("date", ""), "src": gulf.get("src", "a public gold-rate site")}


def _nd(v, dec):
    return f"{v:,.{dec}f}"


CUR_NAME = {"AED": ("🇦🇪", "UAE Dirham", "യുഎഇ ദിർഹം"), "SAR": ("🇸🇦", "Saudi Riyal", "സൗദി റിയാൽ"), "QAR": ("🇶🇦", "Qatari Riyal", "ഖത്തർ റിയാൽ"),
            "KWD": ("🇰🇼", "Kuwaiti Dinar", "കുവൈറ്റ് ദിനാർ"), "OMR": ("🇴🇲", "Omani Rial", "ഒമാനി റിയാൽ"), "BHD": ("🇧🇭", "Bahraini Dinar", "ബഹ്റൈൻ ദിനാർ")}


def _compare_card(lang, rows, rate, usd, fk, gd, pre=None):
    """One compact tool: pick country, karat and weight; see the Gulf shop price, the Kerala price in the same currency and the gap."""
    ml = lang == "ml"
    r24 = rc.gram(rate, 24)
    data = {x["cur"]: {"n": CUR_NAME[x["cur"]][0] + " " + CUR_NAME[x["cur"]][2 if ml else 1], "d": x["dec"],
                       "g": [round(x["l22"], 4), round(x["l24"], 4)], "k": [round(rate / usd * x["peg"], 6), round(r24 / usd * x["peg"], 6)],
                       "i": [round(x["l22"] * usd / x["peg"], 4), round(x["l24"] * usd / x["peg"], 4)]} for x in rows}
    kerala = [rate, r24]
    opts = "".join(f'<option value="{x["cur"]}"{" selected" if x["cur"] == pre else ""}>{CUR_NAME[x["cur"]][0]} {CUR_NAME[x["cur"]][2 if ml else 1]}</option>' for x in rows)
    wts = [(1, "1 ഗ്രാം" if ml else "1 gram"), (8, "1 പവൻ (8 ഗ്രാം)" if ml else "1 pavan (8 g)"), (10, "10 ഗ്രാം" if ml else "10 g"),
           (16, "2 പവൻ" if ml else "2 pavan"), (20, "20 ഗ്രാം" if ml else "20 g"), (30, "30 ഗ്രാം" if ml else "30 g"), (32, "4 പവൻ" if ml else "4 pavan"), (40, "40 ഗ്രാം" if ml else "40 g"), (64, "8 പവൻ" if ml else "8 pavan"), (100, "100 ഗ്രാം" if ml else "100 g")]
    wopts = "".join(f'<option value="{g}"{" selected" if g == 8 else ""}>{t}</option>' for g, t in wts)
    T = (dict(h="ഗൾഫ് vs കേരള സ്വർണവില: താരതമ്യം", c="രാജ്യം", w="തൂക്കം", gulf="ഗൾഫ് ജ്വല്ലറി", ker="കേരളം", diff="വ്യത്യാസം", ch="കുറവ്", co="കൂടുതൽ", inw="ൽ", sel="രാജ്യം, കാരറ്റ്, തൂക്കം",
              note=f"ഗൾഫ് ജ്വല്ലറി നിരക്ക് ({gd}), കേരള ബോർഡ് നിരക്ക് ({pg.dlabel(fk, 'ml')}-ലെ വിനിമയ നിരക്ക്, ₹{usd:.2f} = 1 ഡോളർ). സ്വർണത്തിന്റെ വില മാത്രം: പണിക്കൂലി, വാറ്റ്, ജിഎസ്ടി, ഇറക്കുമതി തീരുവ എന്നിവ ഉൾപ്പെടുന്നില്ല. ഒമാനിൽ 22K വില 24K-യിൽ നിന്ന് കണക്കാക്കിയത്.")
         if ml else
         dict(h="Gulf vs Kerala gold price: compare", c="Country", w="Weight", gulf="Gulf shop", ker="Kerala", diff="Difference", ch="cheaper", co="costlier", inw="in", sel="Country, karat and weight",
              note=f"Gulf shop rates ({gd}) against the Kerala board rate, at the exchange rate of {pg.dlabel(fk, 'en')} (₹{usd:.2f} to the US dollar). Gold value only: making charges, VAT, GST and import duties are not included. Oman's 22K is worked out from its 24K rate."))
    j = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return f'''<section class="cur" id="gulf-compare" aria-label="{T["sel"]}">
<h2>{T["h"]}</h2>
<div class="cur-bar"><select id="cm-c" aria-label="{T["c"]}">{opts}</select>
<div class="cur-k" role="group" aria-label="Karat"><button type="button" class="on" data-k="0">22K</button><button type="button" data-k="1">24K</button></div>
<select id="cm-w" aria-label="{T["w"]}">{wopts}</select></div>
<div class="cur-g"><div class="cur-c"><span>{T["gulf"]}</span><b id="cm-a"></b><small id="cm-ai"></small></div>
<div class="cur-c"><span>{T["ker"]}</span><b id="cm-b"></b><small id="cm-bi"></small></div></div>
<p class="cur-d" id="cm-d" aria-live="polite"></p>
<p class="small">{T["note"]}</p>
<script>(function(){{var D={j},K={json.dumps(kerala)},CH="{T["ch"]}",CO="{T["co"]}",DF="{T["diff"]}",k=0,
C=document.getElementById("cm-c"),W=document.getElementById("cm-w"),$=function(i){{return document.getElementById(i)}};
function f(v,d){{return v.toLocaleString("en-US",{{minimumFractionDigits:d,maximumFractionDigits:d}})}}
function r(v){{return "₹"+Math.round(v).toString().replace(/\\B(?=(\\d{{2}})*\\d{{3}}(?!\\d))/g,",")}}
function u(){{var c=C.value,x=D[c],w=+W.value,a=x.g[k]*w,b=x.k[k]*w,ia=x.i[k]*w,ib=K[k]*w,df=ib-ia,p=Math.abs(df)/ib*100;
$("cm-a").textContent=c+" "+f(a,x.d);$("cm-ai").textContent="≈ "+r(ia);$("cm-b").textContent=c+" "+f(b,x.d);$("cm-bi").textContent=r(ib);
$("cm-d").innerHTML=DF+": <b>"+r(Math.abs(df))+" ("+p.toFixed(1)+"%) "+(df>=0?CH:CO)+"</b>"}}
C.addEventListener("change",u);W.addEventListener("change",u);
Array.prototype.forEach.call(document.querySelectorAll(".cur-k button"),function(bt){{bt.addEventListener("click",function(){{k=+bt.dataset.k;Array.prototype.forEach.call(document.querySelectorAll(".cur-k button"),function(o){{o.classList.toggle("on",o===bt)}});u()}})}});u()}})();</script>
</section>'''


def _notify_card(lang, rows, pre=None):
    """Pick Gulf countries, get a push at about 10 am local time, install the app."""
    ml = lang == "ml"
    T = (dict(h="എല്ലാ ദിവസവും രാവിലെ 10 മണിക്ക് സ്വർണവില", sub="നിങ്ങളുടെ രാജ്യം തിരഞ്ഞെടുക്കൂ. ആ രാജ്യത്തെ 22K, 24K വില ദിർഹം/റിയാൽ/ദിനാറിൽ, കേരള വിലയോടൊപ്പം രാവിലെ 10 മണിക്ക് (അവിടത്തെ സമയം) നോട്ടിഫിക്കേഷനായി ലഭിക്കും.",
              on="നോട്ടിഫിക്കേഷൻ ഓണാക്കുക", off="ഓഫാക്കുക", app="ആപ്പ് ഇൻസ്റ്റാൾ ചെയ്യുക", note="ഒന്നിലധികം രാജ്യങ്ങൾ തിരഞ്ഞെടുത്താൽ ഓരോന്നിനും ഓരോ സന്ദേശം വരും. എപ്പോൾ വേണമെങ്കിലും ഓഫാക്കാം.")
         if ml else
         dict(h="Gold rate every morning at 10 am", sub="Pick your countries. At 10 am local time you get that country's 22K and 24K rate in dirhams, riyals or dinars, next to the Kerala rate.",
              on="Turn on notifications", off="Turn off", app="Install the app", note="Pick more than one country and you get one message for each. Turn it off any time."))
    chips = "".join(f'<label class="gp-c"><input type="checkbox" value="{x["code"]}"{" checked" if x["code"] == pre else ""}><span>{CUR_NAME[x["cur"]][0]} {CUR_NAME[x["cur"]][2 if ml else 1].split()[0]}</span></label>' for x in rows)
    return f'''<section class="cur gp" id="gp" data-lang="{lang}" aria-labelledby="gp-h">
<h2 id="gp-h">{T["h"]}</h2><p class="small">{T["sub"]}</p>
<div class="gp-n"><div class="gp-chips" role="group" aria-label="{T["h"]}">{chips}</div>
<div class="gp-act"><button type="button" class="btn gp-go">{T["on"]}</button><button type="button" class="gp-off" hidden>{T["off"]}</button></div>
<p class="gp-msg" role="status" aria-live="polite"></p><p class="small">{T["note"]}</p></div>
<div class="gp-a"><img src="/icon-gulf-192.png" width="44" height="44" alt="Gulf Gold Rate app icon" class="gp-ic"><button type="button" class="gp-inst">{T["app"]}</button><span class="small gp-ih"></span></div>
</section>'''


def _build(lang, base, rate, date, updated, c):
    ml = lang == "ml"
    names = CUR_ML if ml else CUR_EN
    rows, usd, fk = c["rows"], c["usd"], c["fk"]
    ae = next(x for x in rows if x["code"] == "AE")
    gd = pg.dlabel(c["gdate"], lang) if c["gdate"] else ("ഏറ്റവും പുതിയ അപ്ഡേറ്റ്" if ml else "the latest update")
    kd = pg.dlabel(date, lang)
    cheaper = ae["diff"] >= 0
    diff_p = abs(ae["diff"]) * 8
    pct = abs(ae["diff"]) / rate * 100
    # ---- table 1: Gulf shop rates
    t1 = []
    for x in rows:
        d = x["diff"] * 8
        word = (("കുറവ്" if d >= 0 else "കൂടുതൽ") if ml else ("cheaper" if d >= 0 else "costlier"))
        t1.append(f"<tr><td>{names[x['code']]}</td><td>{x['cur']} {_nd(x['l24'], x['dec'])}</td><td>{x['cur']} {_nd(x['l22'], x['dec'])}</td>"
                  f"<td>₹{pg.inr(x['inr'])}</td><td>₹{pg.inr(x['inr'] * 8)}</td><td>₹{pg.inr(abs(d))} {word}</td></tr>")
    h1 = (["രാജ്യം", "24K (പ്രാദേശിക)", "22K (പ്രാദേശിക)", "22K ഗ്രാമിന് (₹)", "പവന് (₹)", "കേരളത്തെ അപേക്ഷിച്ച് (പവന്)"] if ml
          else ["Country", "24K (local)", "22K (local)", "22K per gram (₹)", "Per pavan (₹)", "Against Kerala (per pavan)"])
    # ---- table 2: Kerala rate in Gulf currencies
    tb = lambda rr, hh, cls="sm m": eg._table(rr, hh, cls)

    if ml:
        title = "ഗൾഫ് സ്വർണവില ഇന്ന്: യുഎഇ, സൗദി, ഖത്തർ, ഒമാൻ, കുവൈറ്റ്"
        desc = (f"യുഎഇയിൽ ഇന്ന് 22K സ്വർണം ഗ്രാമിന് AED {ae['l22']:,.2f}, ഏകദേശം ₹{pg.inr(ae['inr'] * 8)} (പവൻ). കേരളത്തിൽ ₹{pg.inr(rate * 8)}. "
                "സൗദി, ഖത്തർ, കുവൈറ്റ്, ഒമാൻ, ബഹ്റൈൻ വിലകളും.")
        h_main = "ഗൾഫിലെ ഇന്നത്തെ സ്വർണവില (പ്രവാസികൾക്ക്)"
        lead = (f"{gd}-ന് യുഎഇയിൽ 22K സ്വർണത്തിന് ഗ്രാമിന് AED {ae['l22']:,.2f} ആണ്; ഒരു ഡോളറിന് ₹{usd:.2f} എന്ന നിരക്കിൽ ഇത് ഏകദേശം ഗ്രാമിന് ₹{pg.inr(ae['inr'])}, "
                f"പവന് ₹{pg.inr(ae['inr'] * 8)}. {kd}-ലെ കേരള നിരക്ക് ഗ്രാമിന് ₹{pg.inr(rate)} (പവന് ₹{pg.inr(rate * 8)}). "
                f"സ്വർണത്തിന്റെ വില മാത്രം നോക്കിയാൽ യുഎഇയിൽ പവന് ഏകദേശം ₹{pg.inr(diff_p)} ({pct:.1f}%) {'കുറവാണ്' if cheaper else 'കൂടുതലാണ്'}.")
        h_t1, n_t1 = "ഗൾഫ് രാജ്യങ്ങളിലെ 22K, 24K വില", f"ജ്വല്ലറി നിരക്കുകൾ ({esc(gd)}), ഒരു ഡോളറിന് ₹{usd:.2f} എന്ന നിരക്കിൽ രൂപയിലേക്ക് മാറ്റിയത്. പണിക്കൂലിയും നികുതികളും ഉൾപ്പെടുന്നില്ല. 22K വില ലഭ്യമല്ലാത്ത രാജ്യങ്ങളിൽ 24K വിലയിൽ നിന്ന് കണക്കാക്കിയതാണ്."
        h_buy = "ഗൾഫിൽ വാങ്ങണോ, കേരളത്തിൽ വാങ്ങണോ?"
        buy = [("ഇറക്കുമതി തീരുവ:", "കേരളത്തിലെ വിലയിൽ ഇന്ത്യയുടെ ഇറക്കുമതി തീരുവ പ്രതിഫലിക്കുന്നു; ഗൾഫ് ഷോപ്പ് നിരക്കുകളിൽ അത് ഉൾപ്പെടുന്നില്ല. അതുകൊണ്ടാണ് ഗൾഫിൽ സ്വർണത്തിന് വില കുറഞ്ഞു കാണുന്നത്."),
               ("നികുതിയും പണിക്കൂലിയും:", "യുഎഇയിൽ ആഭരണങ്ങൾക്ക് 5% വാറ്റ് ഉണ്ട്; കേരളത്തിൽ ജിഎസ്ടി ബാധകം. രണ്ടിടത്തും പണിക്കൂലി കടയും ഡിസൈനും അനുസരിച്ച് മാറും; ഇത് അന്തിമ ബില്ലിൽ വലിയ വ്യത്യാസം വരുത്തും."),
               ("ഹാൾമാർക്കും മാറ്റി വാങ്ങലും:", "കേരളത്തിൽ BIS ഹാൾമാർക്കും HUID-യും ഉള്ള ആഭരണം നാട്ടിലെ ജ്വല്ലറികളിൽ വിൽക്കാനും മാറ്റി വാങ്ങാനും എളുപ്പമാണ്. ഗൾഫിൽ വാങ്ങിയ ആഭരണത്തിന് മാറ്റി വാങ്ങൽ വ്യവസ്ഥകൾ കടയോട് ചോദിച്ച് എഴുതി വാങ്ങുക."),
               ("യാത്രാച്ചെലവ്:", "നാട്ടിലേക്ക് കൊണ്ടുവരുമ്പോൾ കസ്റ്റംസ് പരിധി ശ്രദ്ധിക്കണം; വിവാഹം പോലെ വലിയ വാങ്ങൽ നാട്ടിൽ കുടുംബം വഴി അന്നത്തെ നിരക്കിൽ ചെയ്യുന്നതും പലർക്കും സൗകര്യമാണ്.")]
        h_cus = "ഗൾഫിൽ നിന്ന് സ്വർണം കൊണ്ടുവരാനുള്ള കസ്റ്റംസ് നിയമം"
        cus = [f"ഒരു വർഷത്തിലധികം വിദേശത്ത് താമസിച്ച ശേഷം മടങ്ങുന്നവർക്ക് ബാഗേജ് ചട്ടം 2026 പ്രകാരം തീരുവയില്ലാതെ സ്ത്രീകൾക്ക് 40 ഗ്രാം വരെയും പുരുഷന്മാർക്ക് 20 ഗ്രാം വരെയും സ്വർണാഭരണം കൊണ്ടുവരാം എന്ന് <a href=\"{SOURCE_KT}\" rel=\"noopener\" target=\"_blank\">ഖലീജ് ടൈംസ് റിപ്പോർട്ട് ചെയ്യുന്നു</a>; മുമ്പുണ്ടായിരുന്ന മൂല്യപരിധി ഇപ്പോഴില്ല.",
               "സ്വർണക്കട്ടി, നാണയം, ബിസ്കറ്റ് എന്നിവ ഈ ഇളവിൽ ഉൾപ്പെടുന്നില്ല.",
               "പരിധിക്ക് മുകളിലുള്ള സ്വർണം നിരോധിച്ചിട്ടില്ല; പക്ഷേ അത് വെളിപ്പെടുത്തി (ഡിക്ലയർ ചെയ്ത്) തീരുവ അടയ്ക്കണം. വെളിപ്പെടുത്താതിരുന്നാൽ പിഴയോ പിടിച്ചെടുക്കലോ വരാം. വാങ്ങിയതിന്റെ ബിൽ സൂക്ഷിക്കുക.",
               "ചട്ടങ്ങൾ മാറാം. യാത്രയ്ക്ക് മുമ്പ് കസ്റ്റംസ് (CBIC) വെബ്സൈറ്റിലെ നിലവിലെ ചട്ടം പരിശോധിക്കുക."]
        h_faq = "ഗൾഫ് സ്വർണവിലയെക്കുറിച്ച് സാധാരണ ചോദ്യങ്ങൾ"
        faqs = [
            ("ഗൾഫിൽ സ്വർണം കേരളത്തേക്കാൾ വിലകുറവാണോ?", f"{gd}-ന് യുഎഇ 22K വില പവന് ഏകദേശം ₹{pg.inr(ae['inr'] * 8)} ആണ്; കേരളത്തിൽ ₹{pg.inr(rate * 8)}. ഇത് സ്വർണത്തിന്റെ വില മാത്രമാണ്; പണിക്കൂലി, വാറ്റ്, ജിഎസ്ടി, കസ്റ്റംസ് നിയമം എന്നിവ അധികമാണ്."),
            ("ദുബായ് സ്വർണവില ദിർഹത്തിൽ എത്രയാണ്?", f"{gd}-ന് 22K ഗ്രാമിന് AED {ae['l22']:,.2f}, 24K ഗ്രാമിന് AED {ae['l24']:,.2f}."),
            ("കേരളത്തിലെ സ്വർണവില ദിർഹത്തിൽ എത്രയാണ്?", f"{kd}-ന് 22K ഒരു പവന് (8 ഗ്രാം) ₹{pg.inr(rate * 8)}; ഇത് ഇന്നത്തെ നിരക്കിൽ ഏകദേശം AED {_nd(rate * 8 / usd * 3.6725, 2)}."),
            ("ഗൾഫിലെ നിരക്ക് എവിടെ നിന്നാണ്?", f"ഓരോ രാജ്യത്തെയും പ്രസിദ്ധീകരിച്ച ജ്വല്ലറി നിരക്കുകൾ ({c['src']}, {gd}) {pg.dlabel(fk, 'ml')}-ലെ ഡോളർ–രൂപ വിനിമയ നിരക്കിൽ (₹{usd:.2f}) മാറ്റിയതാണ്."),
            ("നാട്ടിലെ കുടുംബത്തിന് ഏത് നിരക്കാണ് ബാധകം?", "കേരളത്തിലെ എല്ലാ ജില്ലകളിലും ഒരേ ദിവസ AKGSMA നിരക്കാണ്. കട തിരഞ്ഞെടുക്കുമ്പോൾ പണിക്കൂലി ശതമാനം എഴുതി വാങ്ങി താരതമ്യം ചെയ്യുക; ഹാൾമാർക്കും HUID-യും പരിശോധിക്കുക."),
        ]
        crumb = "ഗൾഫ് സ്വർണവില"
        links = (f'<p class="small"><a href="uae-gold-rate-today.html">യുഎഇ</a> · <a href="saudi-gold-rate-today.html">സൗദി</a> · <a href="qatar-gold-rate-today.html">ഖത്തർ</a> · <a href="kuwait-gold-rate-today.html">കുവൈറ്റ്</a> · <a href="oman-gold-rate-today.html">ഒമാൻ</a> · <a href="bahrain-gold-rate-today.html">ബഹ്റൈൻ</a> · '
                 f'<a href="../{eg.DUBAI_SLUG}">ദുബായ് vs കേരളം (English)</a> · <a href="../#s-gulf">ഏത് കാരറ്റും തൂക്കവും താരതമ്യം ചെയ്യുക</a> · '
                 '<a href="gold-rate-kochi.html">ജില്ലകളിലെ വില</a>. വില ഏകദേശമാണ്.</p>')
        cta = '<div class="box"><a class="btn" href="./">ഇന്നത്തെ കേരള സ്വർണവില</a><p class="small">കേരളത്തിലെ 22K, 24K, 18K വിലയും കാൽക്കുലേറ്ററും.</p></div>'
        h_intro = "ഗൾഫ് സ്വർണവില ഇന്ന്"
    else:
        title = "Gulf Gold Rate Today: UAE, Saudi, Qatar, Oman, Kuwait & More"
        desc = (f"UAE 22K gold today: AED {ae['l22']:,.2f} per gram, about ₹{pg.inr(ae['inr'] * 8)} per pavan, against ₹{pg.inr(rate * 8)} in Kerala. "
                "Saudi, Qatar, Kuwait, Oman, Bahrain too.")
        h_intro = "Gulf Gold Rate Today for Malayalis"
        h_main = ""
        lead = (f"On {gd}, 22K gold in the UAE costs AED {ae['l22']:,.2f} per gram, about ₹{pg.inr(ae['inr'])} per gram or ₹{pg.inr(ae['inr'] * 8)} per pavan "
                f"at ₹{usd:.2f} to the US dollar. Kerala's rate on {kd} is ₹{pg.inr(rate)} per gram (₹{pg.inr(rate * 8)} per pavan), so the gold itself is "
                f"{'cheaper' if cheaper else 'costlier'} in the UAE by about ₹{pg.inr(diff_p)} per pavan ({pct:.1f}%).")
        h_t1, n_t1 = "22K and 24K gold in the Gulf, in rupees", (f"Gulf shop rates ({esc(gd)}), converted at ₹{usd:.2f} per US dollar. Making charges, VAT and other taxes are not included. "
                                                                  "Where a country shows no 22K rate, it is worked out from the 24K rate.")
        h_buy = "Buy in the Gulf or in Kerala?"
        buy = [("Import duty.", "Kerala's price reflects India's import duty on gold, which Gulf shop rates do not include. That is the main reason gold can look cheaper in the Gulf."),
               ("Taxes and making charges.", "The UAE adds 5% VAT on jewellery and Kerala adds GST. Making charges differ by shop and design in both places and can change the final bill more than the rate does."),
               ("Hallmark and resale.", "Jewellery with a BIS hallmark and HUID is easy to sell or exchange at jewellers in Kerala. For gold bought in the Gulf, ask the shop for its buy-back and exchange terms in writing."),
               ("Convenience.", "For a wedding, many families buy in Kerala on the day's rate, with a relative at the shop, instead of carrying gold home. Share this page's Kerala rate so both sides see the same number.")]
        h_cus = "Bringing gold from the Gulf to Kerala: customs rules"
        cus = [f"Under the Baggage Rules, 2026, <a href=\"{SOURCE_KT}\" rel=\"noopener\" target=\"_blank\">as reported by Khaleej Times</a>, Indian travellers who have stayed abroad for more than one year can bring up to 40 g of gold jewellery (women) or 20 g (men) without duty. The earlier value caps are no longer part of the rule.",
               "Gold bars, coins and biscuits are not covered by this allowance.",
               "Gold above the limit is not banned, but it must be declared and duty paid on the excess. Not declaring it can lead to penalties or seizure. Keep your purchase invoices.",
               "Rules change. Check the current notice on the customs (CBIC) website before you travel."]
        h_faq = "Questions about Gulf gold prices"
        faqs = [
            ("Is gold cheaper in the Gulf than in Kerala?", f"On {gd} the UAE 22K shop rate converts to about ₹{pg.inr(ae['inr'] * 8)} per pavan, against ₹{pg.inr(rate * 8)} in Kerala, so it is {'cheaper' if cheaper else 'costlier'} by about ₹{pg.inr(diff_p)} per pavan. This compares the gold only; making charges, VAT, GST and customs rules are extra."),
            ("What is the 22K gold rate in Dubai in dirhams?", f"On {gd} it is AED {ae['l22']:,.2f} per gram for 22K and AED {ae['l24']:,.2f} per gram for 24K."),
            ("What is the Kerala gold rate in dirhams?", f"On {kd} one pavan (8 g) of 22K gold is ₹{pg.inr(rate * 8)} in Kerala, which is about AED {_nd(rate * 8 / usd * 3.6725, 2)} at today's rate."),
            ("Where do the Gulf prices on this page come from?", f"They are shop rates published for each country ({c['src']}, {gd}), converted to rupees at the dollar–rupee exchange rate of {pg.dlabel(fk, 'en')} (₹{usd:.2f})."),
            ("Which rate applies to my family in Kerala?", "The same daily AKGSMA rate applies in every Kerala district. When your family chooses a shop, compare the making charge percentage in writing and check the BIS hallmark and HUID."),
        ]
        crumb = "Gulf gold rate today"
        links = (f'<p class="small"><a href="uae-gold-rate-today.html">UAE gold rate</a> · <a href="saudi-gold-rate-today.html">Saudi gold rate</a> · <a href="qatar-gold-rate-today.html">Qatar gold rate</a> · <a href="kuwait-gold-rate-today.html">Kuwait gold rate</a> · <a href="oman-gold-rate-today.html">Oman gold rate</a> · <a href="bahrain-gold-rate-today.html">Bahrain gold rate</a> · '
                 f'<a href="{eg.DUBAI_SLUG}">Gold rate Dubai vs Kerala</a> · <a href="./#s-gulf">Compare any karat and weight</a> · '
                 '<a href="gold-rate-kochi.html">District rates in Kerala</a> · <a href="gold-rate-history.html">Kerala gold rate history</a>. Rates are indicative.</p>')
        cta = '<div class="box"><a class="btn" href="./">Kerala gold rate today</a><p class="small">22K, 24K and 18K rates, charts and the bill calculator.</p></div>'

    node, faq_html = eg._faq(faqs)
    pre = "../" if ml else ""
    crumb_home = f'<p class="crumb"><a href="{"./" if ml else "./"}">{"ഹോം" if ml else "Home"}</a> › {crumb}</p>'
    sec = lambda h, n, t: f"<h2>{h}</h2>{t}<p class=\"small\">{n}</p>"
    buy_html = "".join(f"<li><strong>{a}</strong> {b}</li>" for a, b in buy)
    cus_html = "".join(f"<li>{x}</li>" for x in cus)
    if ml:
        short = (f"യുഎഇയിൽ 22K പവന് ഏകദേശം ₹{pg.inr(ae['inr'] * 8)}; കേരളത്തിൽ ₹{pg.inr(rate * 8)}. "
                 f"സ്വർണവില മാത്രം നോക്കിയാൽ ഏകദേശം ₹{pg.inr(diff_p)} ({pct:.1f}%) {'കുറവ്' if cheaper else 'കൂടുതൽ'}.")
    else:
        short = (f"UAE 22K is about ₹{pg.inr(ae['inr'] * 8)} per pavan against ₹{pg.inr(rate * 8)} in Kerala: "
                 f"about ₹{pg.inr(diff_p)} ({pct:.1f}%) {'cheaper' if cheaper else 'costlier'}.")
    hero = (f'<section class="phero"><span class="gems" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></span><div class="phero-in">\n'
            f'<h1>{h_intro}</h1>\n<p class="lead">{esc(short)}</p>\n{pg.stamp_gulf_html(updated, lang, c["gdate"], c["src"], fk, usd)}\n'
            f'<div class="rate-card"><div><span class="rk">{"യുഎഇ 22K ഗ്രാമിന്" if ml else "UAE 22K per gram"}</span><span class="rv">AED {ae["l22"]:,.2f}</span></div>'
            f'<div><span class="rk">{"കേരളം 22K ഗ്രാമിന്" if ml else "Kerala 22K per gram"}</span><span class="rv">₹{pg.inr(rate)}</span></div></div>\n'
            f'<p class="small">{"സ്വർണത്തിന്റെ വില മാത്രം: പണിക്കൂലി, വാറ്റ്, ജിഎസ്ടി, തീരുവ എന്നിവ അധികമാണ്." if ml else "Gold value only. Making charges, VAT, GST and duties are extra."}</p>\n</div></section>\n')
    import gulf_country_gen as gc
    main = (f"{crumb_home}\n{gc.hub_cards(lang, rows)}\n{_compare_card(lang, rows, rate, usd, fk, gd)}\n{_notify_card(lang, rows)}\n"
            + sec(h_t1, n_t1, tb(t1, h1))
            + customs_calc.build(lang, rate)
            + f'\n{cta}\n<h2>{h_buy}</h2><ul class="list">{buy_html}</ul>\n<h2>{h_cus}</h2><ul class="list">{cus_html}</ul>\n'
            + f'<h2>{h_faq}</h2>\n<div class="faq">{faq_html}</div>\n{links}')
    page = (gm._page(base, SLUG, title, desc, updated, [node], crumb, main) if ml
            else eg._page(base, SLUG, title, desc, updated, [node], crumb, main, alt=base + "ml/" + SLUG))
    page = page.replace('<main class="page">', hero + '<main class="page">', 1)
    return _finish(page, ml)


def _finish(page, ml):
    # the page links (Home, About, Contact, Privacy, language) sit at the bottom of the Gulf pages, not in the header
    m = re.search(r'<nav aria-label="Pages">.*?</nav>', page, re.S)
    if m:
        page = page.replace(m.group(0), "", 1).replace('<div class="foot-in">', '<div class="foot-in">' + m.group(0).replace('<nav ', '<nav class="foot-nav" ', 1), 1)
        page = page.replace('<a href="about.html">About</a> · <a href="contact.html">Contact</a> · <a href="privacy.html">Privacy</a> · ', '', 1)
    page = page.replace('<link rel="apple-touch-icon" href="apple-touch-icon.png">', '<link rel="apple-touch-icon" href="/apple-touch-icon-gulf.png">')
    page = page.replace('<link rel="apple-touch-icon" href="../apple-touch-icon.png">', '<link rel="apple-touch-icon" href="/apple-touch-icon-gulf.png">')
    man = "/manifest-gulf-ml.webmanifest" if ml else "/manifest-gulf.webmanifest"
    return page.replace("</head>", f'<link rel="manifest" href="{man}">\n<meta name="apple-mobile-web-app-title" content="Gulf Gold">\n<script src="/gulf-push.js" defer></script>\n</head>', 1)


def all_pages(base, rate, date, updated, g):
    c = _calc(rate, g)
    if not c:
        return {}
    return {SLUG: _build("en", base, rate, date, updated, c), "ml/" + SLUG: _build("ml", base, rate, date, updated, c)}
