"""Small client-side calculator: customs duty on gold jewellery brought from the Gulf to India.
Allowance (40 g women / 20 g others after more than a year abroad) is from the 2026 Baggage Rules as reported by Khaleej Times;
the duty rate on the excess is NOT published in those reports, so it is an editable field, pre-filled with 6% and flagged to be checked."""
import html

T = {
    "en": dict(h="Customs duty calculator: gold jewellery from the Gulf", sub="Estimate the duty on jewellery above your free allowance. Edit the duty rate to match the current customs notice.",
               who="Passenger", w="Woman", m="Man or other", stay="Time lived abroad", y1="More than 1 year", y0="1 year or less", gr="Jewellery weight (g)",
               val="Value per gram (₹)", rate="Duty rate on the excess (%)", fa="Free allowance", tw="Taxable weight", tv="Taxable value", duty="Estimated duty",
               note="Estimate only. The 40 g (women) and 20 g (men) allowance applies to people who lived abroad for more than one year; for shorter stays no allowance is assumed here, so check customs. The duty rate is not confirmed on this page: confirm the current rate and how customs values your jewellery on the CBIC website. Gold bars and coins are dutiable from the first gram.", g="g", none="No free allowance"),
    "ml": dict(h="കസ്റ്റംസ് ഡ്യൂട്ടി കാൽക്കുലേറ്റർ: ഗൾഫിൽ നിന്നുള്ള സ്വർണാഭരണം", sub="സൗജന്യ പരിധിക്ക് മുകളിലുള്ള ആഭരണത്തിന്റെ ഡ്യൂട്ടി കണക്കാക്കാം. ഡ്യൂട്ടി നിരക്ക് നിലവിലെ കസ്റ്റംസ് വിജ്ഞാപനം അനുസരിച്ച് മാറ്റുക.",
               who="യാത്രക്കാരൻ", w="സ്ത്രീ", m="പുരുഷൻ / മറ്റുള്ളവർ", stay="വിദേശത്ത് താമസിച്ച കാലം", y1="1 വർഷത്തിൽ കൂടുതൽ", y0="1 വർഷമോ അതിൽ കുറവോ", gr="ആഭരണത്തിന്റെ തൂക്കം (ഗ്രാം)",
               val="ഗ്രാമിന് വില (₹)", rate="അധിക തൂക്കത്തിലെ ഡ്യൂട്ടി നിരക്ക് (%)", fa="സൗജന്യ പരിധി", tw="നികുതി ബാധകമായ തൂക്കം", tv="നികുതി ബാധകമായ മൂല്യം", duty="കണക്കാക്കിയ ഡ്യൂട്ടി",
               note="ഏകദേശ കണക്ക് മാത്രം. സ്ത്രീകൾക്ക് 40 ഗ്രാം, പുരുഷന്മാർക്ക് 20 ഗ്രാം പരിധി ഒരു വർഷത്തിലധികം വിദേശത്ത് താമസിച്ചവർക്കാണ്; കുറഞ്ഞ കാലത്തേക്ക് ഇവിടെ പരിധി കണക്കാക്കിയിട്ടില്ല, കസ്റ്റംസിൽ ചോദിക്കുക. ഡ്യൂട്ടി നിരക്ക് ഈ പേജിൽ സ്ഥിരീകരിച്ചിട്ടില്ല: നിലവിലെ നിരക്കും ആഭരണത്തിന്റെ മൂല്യനിർണയ രീതിയും CBIC വെബ്സൈറ്റിൽ ഉറപ്പാക്കുക. സ്വർണക്കട്ടിയും നാണയവും ആദ്യ ഗ്രാം മുതൽ ഡ്യൂട്ടി ബാധകമാണ്.", g="ഗ്രാം", none="സൗജന്യ പരിധി ഇല്ല"),
}


def build(lang, per_gram):
    t = T[lang]
    e = html.escape
    return f'''<section class="cc" id="customs-calc" aria-labelledby="cc-h">
<h2 id="cc-h">{e(t["h"])}</h2><p class="small">{e(t["sub"])}</p>
<div class="cc-f">
<label>{e(t["who"])}<select id="cc-who"><option value="40">{e(t["w"])}</option><option value="20" selected>{e(t["m"])}</option></select></label>
<label>{e(t["stay"])}<select id="cc-stay"><option value="1" selected>{e(t["y1"])}</option><option value="0">{e(t["y0"])}</option></select></label>
<label>{e(t["gr"])}<input id="cc-g" type="number" inputmode="decimal" min="0" step="0.1" value="50"></label>
<label>{e(t["val"])}<input id="cc-v" type="number" inputmode="decimal" min="0" step="1" value="{int(round(per_gram))}"></label>
<label>{e(t["rate"])}<input id="cc-r" type="number" inputmode="decimal" min="0" step="0.1" value="6"></label>
</div>
<div class="cc-o" aria-live="polite">
<div><span>{e(t["fa"])}</span><b id="cc-fa">–</b></div><div><span>{e(t["tw"])}</span><b id="cc-tw">–</b></div>
<div><span>{e(t["tv"])}</span><b id="cc-tv">–</b></div><div class="cc-t"><span>{e(t["duty"])}</span><b id="cc-d">–</b></div>
</div>
<p class="small">{e(t["note"])}</p>
<script>(function(){{var $=function(i){{return document.getElementById(i)}},U="{e(t["g"])}",N="{e(t["none"])}";
function f(n){{return Math.round(n).toString().replace(/\\B(?=(\\d{{2}})*\\d{{3}}(?!\\d))/g,",")}}
function c(){{var w=+$("cc-g").value||0,v=+$("cc-v").value||0,r=+$("cc-r").value||0,a=$("cc-stay").value==="1"?+$("cc-who").value:0,tw=Math.max(0,w-a),tv=tw*v;
$("cc-fa").textContent=a?a+" "+U:N;$("cc-tw").textContent=(Math.round(tw*100)/100)+" "+U;$("cc-tv").textContent="₹"+f(tv);$("cc-d").textContent="₹"+f(tv*r/100)}}
["cc-who","cc-stay","cc-g","cc-v","cc-r"].forEach(function(i){{$(i).addEventListener("input",c)}});c()}})();</script>
</section>'''
