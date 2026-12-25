"""Small client-side calculator: customs duty on gold jewellery brought from the Gulf to India.
Allowance (40 g women / 20 g others after more than a year abroad) is from the 2026 Baggage Rules as reported by Khaleej Times;
the official pages I could read (PIB, India Budget notifications 14/2026 and 15/2026) give the allowance but no duty percentage.
So DUTY_PCT stays None and the visitor types the rate. When the official rate is confirmed from a CBIC/Gazette source, set DUTY_PCT (and DUTY_SRC) here
and the calculator on every page uses it after the next rebuild."""
DUTY_PCT = None      # no official CBIC/Gazette page found that states the current baggage rate for gold, so the visitor picks or types it
DUTY_SRC = {
    "en": "The duty rate is left for you to choose because we could not confirm today's baggage rate for gold from an official page. CBIC's passenger guide (Customs Clearance of Passengers at a Glance) still lists 6% (5% basic duty plus 1% AIDC) under Notification 45/2025-Customs, but news reports say the gold duty rose to 15% from 13 May 2026. Ask customs or check cbic.gov.in before you travel, then type the rate you are given.",
    "ml": "ഇന്നത്തെ ബാഗേജ് ഡ്യൂട്ടി നിരക്ക് ഔദ്യോഗിക പേജിൽ നിന്ന് സ്ഥിരീകരിക്കാൻ കഴിയാത്തതിനാൽ നിരക്ക് നിങ്ങൾ തിരഞ്ഞെടുക്കാൻ വിട്ടിരിക്കുന്നു. CBIC യാത്രക്കാർക്കുള്ള ഗൈഡിൽ (Customs Clearance of Passengers at a Glance) 45/2025-കസ്റ്റംസ് വിജ്ഞാപനപ്രകാരം 6% (5% അടിസ്ഥാന തീരുവ + 1% AIDC) ആണ് ഇപ്പോഴും കാണിക്കുന്നത്; എന്നാൽ 2026 മേയ് 13 മുതൽ സ്വർണ തീരുവ 15% ആയെന്ന് വാർത്തകൾ പറയുന്നു. യാത്രയ്ക്ക് മുമ്പ് കസ്റ്റംസിൽ ചോദിക്കുകയോ cbic.gov.in പരിശോധിക്കുകയോ ചെയ്ത് ലഭിച്ച നിരക്ക് നൽകുക.",
}
PRESETS = {
    "en": (("6%", 6, "CBIC guide"), ("15%", 15, "reported, from 13 May 2026")),
    "ml": (("6%", 6, "CBIC ഗൈഡ്"), ("15%", 15, "റിപ്പോർട്ട്, 2026 മേയ് 13 മുതൽ")),
}
import html

T = {
    "en": dict(h="Customs duty calculator: gold jewellery from the Gulf", sub="Estimate the duty on jewellery above your free allowance. Choose a rate below or type the one customs gives you.",
               who="Passenger", w="Woman", m="Man or other", stay="Time lived abroad", y1="More than 1 year", y0="1 year or less", gr="Jewellery weight (g)",
               val="Value per gram (₹)", rate="Duty rate on the excess (%)", fa="Free allowance", tw="Taxable weight", tv="Taxable value", duty="Estimated duty",
               note="Estimate only. The 40 g (women) and 20 g (men) allowance applies to people who lived abroad for more than one year; for shorter stays no allowance is assumed here, so check customs. Check the current rate and how customs values jewellery on the CBIC website. Gold bars and coins are dutiable from the first gram.", g="g", none="No free allowance", er="Enter rate"),
    "ml": dict(h="കസ്റ്റംസ് ഡ്യൂട്ടി കാൽക്കുലേറ്റർ: ഗൾഫിൽ നിന്നുള്ള സ്വർണാഭരണം", sub="സൗജന്യ പരിധിക്ക് മുകളിലുള്ള ആഭരണത്തിന്റെ ഡ്യൂട്ടി കണക്കാക്കാം. താഴെ ഒരു നിരക്ക് തിരഞ്ഞെടുക്കുകയോ കസ്റ്റംസ് പറയുന്ന നിരക്ക് നൽകുകയോ ചെയ്യുക.",
               who="യാത്രക്കാരൻ", w="സ്ത്രീ", m="പുരുഷൻ / മറ്റുള്ളവർ", stay="വിദേശത്ത് താമസിച്ച കാലം", y1="1 വർഷത്തിൽ കൂടുതൽ", y0="1 വർഷമോ അതിൽ കുറവോ", gr="ആഭരണത്തിന്റെ തൂക്കം (ഗ്രാം)",
               val="ഗ്രാമിന് വില (₹)", rate="അധിക തൂക്കത്തിലെ ഡ്യൂട്ടി നിരക്ക് (%)", fa="സൗജന്യ പരിധി", tw="നികുതി ബാധകമായ തൂക്കം", tv="നികുതി ബാധകമായ മൂല്യം", duty="കണക്കാക്കിയ ഡ്യൂട്ടി",
               note="ഏകദേശ കണക്കു മാത്രം. സ്ത്രീകൾക്ക് 40 ഗ്രാം, പുരുഷന്മാർക്ക് 20 ഗ്രാം പരിധി ഒരു വർഷത്തിലധികം വിദേശത്ത് താമസിച്ചവർക്കാണ്; കുറഞ്ഞ കാലത്തേക്ക് ഇവിടെ പരിധി കണക്കാക്കിയിട്ടില്ല, കസ്റ്റംസിൽ ചോദിക്കുക. നിലവിലെ നിരക്കും ആഭരണത്തിന്റെ മൂല്യനിർണയ രീതിയും CBIC വെബ്സൈറ്റിൽ പരിശോധിക്കുക. സ്വർണക്കട്ടിയും നാണയവും ആദ്യ ഗ്രാം മുതൽ ഡ്യൂട്ടി ബാധകമാണ്.", g="ഗ്രാം", none="സൗജന്യ പരിധി ഇല്ല", er="നിരക്ക് നൽകുക"),
}


def build(lang, per_gram):
    t = T[lang]
    e = html.escape
    rate_attr = f'value="{DUTY_PCT:g}"' if DUTY_PCT is not None else f'value="" placeholder="%"'
    src = f'<p class="small">{e(DUTY_SRC[lang])}</p>' if DUTY_SRC else ""
    pre = " ".join(f'<button type="button" class="cc-p" data-r="{v}">{e(a)} <small>({e(b)})</small></button>' for a, v, b in PRESETS[lang])
    return f'''<section class="cc" id="customs-calc" aria-labelledby="cc-h">
<h2 id="cc-h">{e(t["h"])}</h2><p class="small">{e(t["sub"])}</p>
<div class="cc-f">
<label>{e(t["who"])}<select id="cc-who"><option value="40">{e(t["w"])}</option><option value="20" selected>{e(t["m"])}</option></select></label>
<label>{e(t["stay"])}<select id="cc-stay"><option value="1" selected>{e(t["y1"])}</option><option value="0">{e(t["y0"])}</option></select></label>
<label>{e(t["gr"])}<input id="cc-g" type="number" inputmode="decimal" min="0" step="0.1" value="50"></label>
<label>{e(t["val"])}<input id="cc-v" type="number" inputmode="decimal" min="0" step="1" value="{int(round(per_gram))}"></label>
<label>{e(t["rate"])}<input id="cc-r" type="number" inputmode="decimal" min="0" step="0.1" {rate_attr}></label>
</div>
<p class="cc-pr small">{pre}</p>
<div class="cc-o" aria-live="polite">
<div><span>{e(t["fa"])}</span><b id="cc-fa">–</b></div><div><span>{e(t["tw"])}</span><b id="cc-tw">–</b></div>
<div><span>{e(t["tv"])}</span><b id="cc-tv">–</b></div><div class="cc-t"><span>{e(t["duty"])}</span><b id="cc-d">–</b></div>
</div>
<p class="small">{e(t["note"])}</p>{src}
<script>(function(){{var $=function(i){{return document.getElementById(i)}},U="{e(t["g"])}",N="{e(t["none"])}",E="{e(t["er"])}";
function f(n){{return Math.round(n).toString().replace(/\\B(?=(\\d{{2}})*\\d{{3}}(?!\\d))/g,",")}}
function c(){{var w=+$("cc-g").value||0,v=+$("cc-v").value||0,r=+$("cc-r").value||0,a=$("cc-stay").value==="1"?+$("cc-who").value:0,tw=Math.max(0,w-a),tv=tw*v;
$("cc-fa").textContent=a?a+" "+U:N;$("cc-tw").textContent=(Math.round(tw*100)/100)+" "+U;$("cc-tv").textContent="₹"+f(tv);$("cc-d").textContent=$("cc-r").value===""?E:"₹"+f(tv*r/100)}}
["cc-who","cc-stay","cc-g","cc-v","cc-r"].forEach(function(i){{$(i).addEventListener("input",c)}});
Array.prototype.forEach.call(document.querySelectorAll(".cc-p"),function(b){{b.addEventListener("click",function(){{$("cc-r").value=b.getAttribute("data-r");c()}})}});c()}})();</script>
</section>'''
