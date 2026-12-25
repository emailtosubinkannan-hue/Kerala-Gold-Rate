"""Malayalam versions of the two question pages in qa_gen (written for ml/). Same numbers and facts as the English pages."""
import html
import ratecalc as rc
from datetime import date as _date

import extra_gen as eg
import guides_gen as gg
import guides_ml_gen as gm
import pages_gen as pg
import qa_gen as qa

D = lambda d: pg.dlabel(d, "ml")
R = lambda n: "₹" + pg.inr(n)


def esc(s):
    return html.escape(s, quote=True)


def _signed(n):
    n = round(n)
    return "മാറ്റമില്ല" if n == 0 else f"₹{pg.inr(abs(n))} " + ("കൂടി" if n > 0 else "കുറഞ്ഞു")


def _faq(faqs):
    node = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    return node, "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)


def _art(base, slug, title, desc, updated):
    return gm._article(base, slug, title, desc, updated) | {"datePublished": qa.PUBLISHED}


def gram(base, rate, date, updated, days):
    g, pv = pg.inr(rate), pg.inr(rate * 8)
    g24, g18 = pg.inr(rc.gram(rate, 24)), pg.inr(rc.gram(rate, 18))
    dl = D(date)
    title = f"1 ഗ്രാം 22K സ്വർണവില ഇന്ന് കേരളത്തിൽ: ₹{g} (22 കാരറ്റ്)"
    desc = f"{dl}: കേരളത്തിൽ 1 ഗ്രാം 22 കാരറ്റ് (22K) സ്വർണത്തിന് ₹{g}. 24K ₹{g24}, 18K ₹{g18}, 1 പവൻ ₹{pv}."
    ds = sorted(days.items())
    prev = [(d_, v) for d_, v in ds if d_ < date]
    chg = ""
    if prev:
        pd_, pv_ = prev[-1]
        diff = rate - pv_
        chg = (f"{D(pd_)}-ലെ വിലയെക്കാൾ ഗ്രാമിന് {_signed(diff)}." if round(diff) else f"{D(pd_)}-ലെ വിലയിൽ നിന്ന് മാറ്റമില്ല.")
    rows = ""
    for n in (1, 2, 4, 5, 8, 10, 20, 50, 100):
        gold, b = pg.bill(rate, n)
        lab = f"{n} ഗ്രാം" + (" (1 പവൻ)" if n == 8 else "")
        rows += f"<tr><td>{lab}</td><td>{R(gold)}</td><td>{R(b)}</td></tr>"
    pur = "".join(f"<tr><td>{k}K</td><td>{R(rc.gram(rate, k))}</td><td>{R(rc.pavan(rate, k))}</td></tr>" for k in (22, 24, 18))
    hist = ""
    last = ds[-10:][::-1]
    for i, (d_, v) in enumerate(last):
        j = len(ds) - 1 - i
        pvv = ds[j - 1][1] if j > 0 else None
        df = None if pvv is None else v - pvv
        ch = "–" if not df else ("+" if df > 0 else "−") + R(abs(df))
        hist += f"<tr><td>{D(d_)}</td><td>{R(v)}</td><td>{ch}</td></tr>"
    b1 = pg.bill(rate, 1)[1]
    faqs = [
        ("ഇന്ന് 1 ഗ്രാം 22 കാരറ്റ് സ്വർണത്തിന് എത്രയാണ് വില?",
         f"{dl}-ന് കേരളത്തിൽ 1 ഗ്രാം 22 കാരറ്റ് (22K) സ്വർണത്തിന് ₹{g} ആണ് (സ്വർണത്തിന്റെ വില മാത്രം). 10% പണിക്കൂലിയും 3% ജിഎസ്ടിയും ചേർത്താൽ 1 ഗ്രാമിന് ഏകദേശം {R(b1)} ആകും."),
        ("ഇന്ത്യയിൽ ഇന്ന് 1 ഗ്രാം 22K സ്വർണത്തിന് എത്രയാണ്?",
         f"ഇന്ത്യയ്ക്ക് മുഴുവനായി ഒരൊറ്റ സ്വർണവില ഇല്ല. ഈ പേജിൽ കേരളത്തിലെ ബോർഡ് നിരക്കാണ് കാണിക്കുന്നത്: {dl}-ന് 22K ഗ്രാമിന് ₹{g}. "
         "മറ്റ് സംസ്ഥാനങ്ങൾ അവരുടെ സ്വന്തം ദൈനംദിന നിരക്ക് പിന്തുടരുന്നു; അത് സാധാരണയായി അടുത്തായിരിക്കും, പക്ഷേ ഒരുപോലെ ആകണമെന്നില്ല. വാങ്ങുന്നതിന് മുമ്പ് നിങ്ങളുടെ നഗരത്തിലെ വില പരിശോധിക്കുക."),
        ("22 കാരറ്റ് 1 ഗ്രാമിന് ഇന്ന് എത്രയാണ്?",
         f"22 കാരറ്റ് എന്നാൽ 22K, 916 എന്നിവ തന്നെയാണ്. {dl}-ന് കേരളത്തിൽ 1 ഗ്രാമിന് ₹{g} (സ്വർണത്തിന്റെ വില മാത്രം)."),
        ("ഇന്ന് 22 സ്വർണത്തിന്റെ വില എത്രയാണ്?",
         f"{dl}-ന് കേരളത്തിൽ 22K സ്വർണം ഗ്രാമിന് ₹{g}, പവന് (8 ഗ്രാം) ₹{pv}. പണിക്കൂലിയും ജിഎസ്ടിയും ഒഴികെയുള്ള വിലയാണിത്."),
        ("22K സ്വർണവും 916 സ്വർണവും ഒന്നാണോ?",
         "അതെ. 24 ഭാഗത്തിൽ 22 ഭാഗം ശുദ്ധസ്വർണമുള്ളതാണ് 22K, അതായത് 91.6% ശുദ്ധി. അതുകൊണ്ടാണ് ജ്വല്ലറികൾ 916 എന്ന് മുദ്ര ചെയ്യുന്നത്."),
        ("ആഭരണത്തിന്റെ വില ഗ്രാം നിരക്കിനെക്കാൾ കൂടുതലാകുന്നത് എന്തുകൊണ്ട്?",
         "ഇവിടെ കാണിക്കുന്നത് സ്വർണത്തിന്റെ വില മാത്രമാണ്. ആഭരണ ബില്ലിൽ പണിക്കൂലി, 3% ജിഎസ്ടി, ചിലപ്പോൾ കല്ലുകൾക്കോ വേസ്റ്റേജിനോ ഉള്ള കിഴിവ് എന്നിവയും ഉണ്ടാകും."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">ഹോം</a> › 1 ഗ്രാം 22K സ്വർണവില</p>
<h1>ഇന്നത്തെ 1 ഗ്രാം 22 കാരറ്റ് സ്വർണവില (കേരളം)</h1>
<p class="lead">{esc(dl)}: കേരളത്തിൽ 1 ഗ്രാം 22 കാരറ്റ് (22K, 916) സ്വർണത്തിന് ₹{g}. 1 പവന് (8 ഗ്രാം) ₹{pv}. {esc(chg)}</p>
{pg.stamp_html(updated, "ml")}
<div class="rate-card"><div><span class="rk">22K ഗ്രാമിന്</span><span class="rv">₹{g}</span></div><div><span class="rk">22K 1 പവൻ (8 ഗ്രാം)</span><span class="rv">₹{pv}</span></div></div>

<h2>തൂക്കം അനുസരിച്ചുള്ള 22K വില</h2>
<div style="overflow-x:auto"><table class="rt"><tr><th>തൂക്കം</th><th>സ്വർണത്തിന്റെ വില</th><th>ഏകദേശ ബിൽ</th></tr>{rows}</table></div>
<p class="small">ഏകദേശ ബില്ലിൽ സ്വർണത്തിന്റെ വിലയോടൊപ്പം 10% പണിക്കൂലിയും 3% ജിഎസ്ടിയും ചേർത്തിട്ടുണ്ട്. യഥാർത്ഥ തുക തീരുമാനിക്കുന്നത് ജ്വല്ലറിയുടെ പണിക്കൂലിയാണ്. <a href="../{gg.G2}">വില കണക്കാക്കുന്ന വിധം (English)</a></p>

<h2>പരിശുദ്ധി അനുസരിച്ച് 1 ഗ്രാം: 22K, 24K, 18K</h2>
<table class="rt"><tr><th>പരിശുദ്ധി</th><th>1 ഗ്രാം</th><th>1 പവൻ (8 ഗ്രാം)</th></tr>{pur}</table>

<h2>1 ഗ്രാം 22K വില: കഴിഞ്ഞ 10 ദിവസം</h2>
<table class="rt"><tr><th>തീയതി</th><th>1 ഗ്രാം (22K)</th><th>മാറ്റം</th></tr>{hist}</table>
<p class="small"><a href="../gold-rate-history.html">2025 മുതലുള്ള സ്വർണവില ചരിത്രം (English)</a></p>

<h2>22 കാരറ്റ്, 22K, 916: എല്ലാം ഒരേ സ്വർണം</h2>
<p>ഈ പേരുകളെല്ലാം അർത്ഥമാക്കുന്നത് 24 ഭാഗത്തിൽ 22 ഭാഗം ശുദ്ധമായ സ്വർണം, അതായത് 91.6% ശുദ്ധസ്വർണം എന്നാണ്. ബാക്കിയുള്ളത് സാധാരണയായി ചെമ്പോ വെള്ളിയോ ആണ്; ആഭരണം ധരിക്കാൻ പാകത്തിന് ഉറപ്പ് നൽകുന്നത് അതാണ്. കേരളത്തിലെ ആഭരണങ്ങൾക്ക് സാധാരണ ഉപയോഗിക്കുന്നത് 22K ആണ്. 24K ഏറെക്കുറെ ശുദ്ധമാണ്, പക്ഷേ മിക്ക ഡിസൈനുകൾക്കും മൃദുവായതിനാൽ അനുയോജ്യമല്ല. 18K-യിൽ സ്വർണം കുറവാണ്, വിലയും കുറവാണ്.</p>

<h2>ഇന്ത്യയിലെ 22K സ്വർണവില</h2>
<p>ഇന്ത്യയ്ക്ക് മുഴുവനായി ഒരൊറ്റ സ്വർണവില ഇല്ല. ഓരോ സംസ്ഥാനത്തെയും നഗരത്തിലെയും വിപണി അവരുടെ സ്വന്തം ദൈനംദിന നിരക്ക് പിന്തുടരുന്നതിനാൽ, ഒരേ ദിവസം 22K ഗ്രാമിന്റെ വില ഓരോ സ്ഥലത്തും അൽപ്പം വ്യത്യാസപ്പെടാം. ഈ പേജിലെ നിരക്ക് ഓൾ കേരള ഗോൾഡ് &amp; സിൽവർ മർച്ചന്റ്സ് അസോസിയേഷൻ (AKGSMA) ഓരോ ദിവസവും രാവിലെ പ്രഖ്യാപിക്കുന്ന കേരള ബോർഡ് നിരക്കാണ്; കേരളത്തിലെ മിക്ക ജ്വല്ലറികളും അത് പിന്തുടരുന്നു.</p>

<h2>ആളുകൾ ചോദിക്കുന്ന ചോദ്യങ്ങൾ</h2>
<div class="faq">{faq_html}</div>
<h2>കൂടുതൽ</h2>
<ul class="list"><li><a href="./">ഇന്നത്തെ കേരള സ്വർണവില</a></li><li><a href="{gg.PAVAN}">1 പവൻ സ്വർണവില ഇന്ന്</a></li><li><a href="{qa.WILL}">കേരളത്തിൽ സ്വർണവില കൂടുമോ?</a></li><li><a href="gold-rate-kochi.html">കൊച്ചിയിലെ സ്വർണവില</a></li></ul>
<p class="small">വിലകൾ സൂചകമാണ്; സാമ്പത്തിക ഉപദേശമല്ല.</p>"""
    return gm._page(base, qa.GRAM, title, desc, updated, [_art(base, qa.GRAM, title, desc, updated), node], "1 ഗ്രാം 22K സ്വർണവില", main)


def pavan(base, rate, date, updated, days):
    g, pv = pg.inr(rate), pg.inr(rate * 8)
    dl = D(date)
    title = f"1 പവന് വില ഇന്ന്: ₹{pv} | 1 പവൻ സ്വർണവില കേരളം"
    desc = f"{dl}: 1 പവന് വില (കേരളം, 22K, 8 ഗ്രാം) ₹{pv}. അര പവൻ മുതൽ 50 പവൻ വരെ, 24K, 18K, പണിക്കൂലിയും ജിഎസ്ടിയും ചേർന്ന ബിൽ."
    ds = sorted(days.items())
    prev = [(d_, v) for d_, v in ds if d_ < date]
    chg = ""
    if prev:
        pd_, pvv = prev[-1]
        diff = round((rate - pvv) * 8)
        chg = (f"{D(pd_)}-ലെ വിലയെക്കാൾ പവന് {_signed(diff)}." if diff else f"{D(pd_)}-ലെ വിലയിൽ നിന്ന് മാറ്റമില്ല.")
    rows = ""
    for lbl, n in (("¼ പവൻ", 2), ("½ പവൻ", 4), ("1 പവൻ", 8), ("1½ പവൻ", 12), ("2 പവൻ", 16), ("2½ പവൻ", 20), ("3 പവൻ", 24), ("4 പവൻ", 32),
                   ("5 പവൻ", 40), ("10 പവൻ", 80), ("15 പവൻ", 120), ("20 പവൻ", 160), ("25 പവൻ", 200), ("50 പവൻ", 400)):
        gold, b = pg.bill(rate, n)
        rows += f"<tr><td>{lbl} ({n} ഗ്രാം)</td><td>{R(gold)}</td><td>{R(b)}</td></tr>"
    pur = "".join(f"<tr><td>{k}K</td><td>{R(rc.gram(rate, k))}</td><td>{R(rc.pavan(rate, k))}</td></tr>" for k in (22, 24, 18))
    hist = ""
    last = ds[-10:][::-1]
    for i, (d_, v) in enumerate(last):
        j = len(ds) - 1 - i
        pvv = ds[j - 1][1] if j > 0 else None
        df = None if pvv is None else (v - pvv) * 8
        ch = "–" if not df else ("+" if df > 0 else "−") + R(abs(df))
        hist += f"<tr><td>{D(d_)}</td><td>{R(v * 8)}</td><td>{ch}</td></tr>"
    b8 = pg.bill(rate, 8)[1]
    faqs = [
        ("ഇന്ന് 1 പവന് വില എത്രയാണ്? (1 പവൻ സ്വർണത്തിന് കേരളത്തിൽ)",
         f"{dl}-ന് 1 പവൻ (8 ഗ്രാം) 22K സ്വർണത്തിന് ₹{pv} ആണ് (സ്വർണത്തിന്റെ വില മാത്രം). 10% പണിക്കൂലിയും 3% ജിഎസ്ടിയും ചേർത്താൽ ഏകദേശ ബിൽ ₹{pg.inr(b8)}."),
        ("1 പവൻ എന്നാൽ എത്ര ഗ്രാം?",
         "ഒരു പവൻ 8 ഗ്രാം ആണ്. ഇംഗ്ലീഷിൽ ഇതിനെ സോവറിൻ (sovereign) എന്നും പവൻ, പവൺ, pawan, pawn എന്നും എഴുതാറുണ്ട്; 1 സോവറിൻ സ്വർണം എന്നാൽ കേരളത്തിൽ അതേ 8 ഗ്രാം തന്നെ."),
        ("ഒരു പവൻ സ്വർണം എങ്ങനെ കണക്കാക്കാം?", f"ഗ്രാം നിരക്കിനെ 8 കൊണ്ട് ഗുണിക്കുക: ₹{g} × 8 = ₹{pv} ({dl})."),
        ("അര പവന് ഇന്ന് എത്രയാണ് വില?", f"അര പവൻ എന്നാൽ 4 ഗ്രാം. {dl}-ന് 22K സ്വർണത്തിന് ₹{pg.inr(rate * 4)} (സ്വർണത്തിന്റെ വില മാത്രം)."),
        ("24K, 18K സ്വർണത്തിൽ 1 പവന് എത്രയാണ്?", f"{dl}-ന് 1 പവൻ 24K സ്വർണത്തിന് ₹{pg.inr(rc.pavan(rate, 24))}, 18K സ്വർണത്തിന് ₹{pg.inr(rc.pavan(rate, 18))}."),
        ("ജ്വല്ലറി പറയുന്ന പവൻ വില ഇവിടത്തെക്കാൾ കൂടുതലാകുന്നത് എന്തുകൊണ്ട്?",
         "ഇവിടെ കാണിക്കുന്നത് സ്വർണത്തിന്റെ വില മാത്രമാണ്. ആഭരണ ബില്ലിൽ പണിക്കൂലി, 3% ജിഎസ്ടി, ചിലപ്പോൾ കല്ലുകൾക്കോ വേസ്റ്റേജിനോ ഉള്ള കിഴിവും ഉണ്ടാകും."),
        ("കൊച്ചി, തൃശൂർ, കോഴിക്കോട് എന്നിവിടങ്ങളിൽ പവൻ വില ഒന്നുതന്നെയാണോ?",
         "കേരളത്തിലെ ജ്വല്ലറികൾ മിക്കവാറും ഒരേ ദൈനംദിന ബോർഡ് നിരക്കാണ് പിന്തുടരുന്നത്, അതിനാൽ പവൻ നിരക്ക് സംസ്ഥാനത്ത് എല്ലായിടത്തും ഒന്നുതന്നെ. പണിക്കൂലിയും ഓഫറുകളും കടകൾ തോറും വ്യത്യാസപ്പെടും."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">ഹോം</a> › 1 പവൻ സ്വർണവില</p>
<h1>ഇന്നത്തെ 1 പവന് വില (കേരളം)</h1>
<p class="lead">{esc(dl)}: ഇന്നത്തെ 1 പവന് വില ₹{pv}. കേരളത്തിൽ 1 പവൻ (8 ഗ്രാം) 22K സ്വർണത്തിന് ₹{pv}, ഗ്രാമിന് ₹{g}. {esc(chg)}</p>
{pg.stamp_html(updated, "ml")}
<p class="small"><a href="../{gg.PAVAN}" hreflang="en-IN" lang="en-IN">Read this page in English</a></p>
<div class="rate-card"><div><span class="rk">22K 1 പവൻ (8 ഗ്രാം)</span><span class="rv">₹{pv}</span></div><div><span class="rk">22K ഗ്രാമിന്</span><span class="rv">₹{g}</span></div></div>

<h2>പവൻ വില പട്ടിക (22K)</h2>
<div style="overflow-x:auto"><table class="rt"><tr><th>തൂക്കം</th><th>സ്വർണത്തിന്റെ വില</th><th>ഏകദേശ ബിൽ</th></tr>{rows}</table></div>
<p class="small">ഏകദേശ ബില്ലിൽ സ്വർണത്തിന്റെ വിലയോടൊപ്പം 10% പണിക്കൂലിയും 3% ജിഎസ്ടിയും ചേർത്തിട്ടുണ്ട്. യഥാർത്ഥ ബിൽ ജ്വല്ലറിയുടെ പണിക്കൂലി അനുസരിച്ച് മാറും.</p>

<h2>പരിശുദ്ധി അനുസരിച്ച് 1 പവൻ</h2>
<table class="rt"><tr><th>പരിശുദ്ധി</th><th>1 ഗ്രാം</th><th>1 പവൻ (8 ഗ്രാം)</th></tr>{pur}</table>

<h2>1 പവൻ വില: കഴിഞ്ഞ 10 ദിവസം</h2>
<table class="rt"><tr><th>തീയതി</th><th>1 പവൻ (22K)</th><th>മാറ്റം</th></tr>{hist}</table>
<p class="small"><a href="../gold-rate-history.html">2025 മുതലുള്ള സ്വർണവില ചരിത്രം (English)</a></p>

<h2>എന്താണ് പവൻ?</h2>
<p>കേരളത്തിൽ സ്വർണത്തിന്റെ തൂക്കം പറയുന്ന അളവാണ് പവൻ. ഒരു പവൻ 8 ഗ്രാം ആണ്. പവൻ വില കിട്ടാൻ ഗ്രാം നിരക്കിനെ 8 കൊണ്ട് ഗുണിക്കുക: ₹{g} × 8 = ₹{pv}. സ്വർണ വ്യാപാരികളുടെ സംഘടന പ്രഖ്യാപിക്കുന്ന 22K (916) സ്വർണത്തിന്റെ രാവിലത്തെ ബോർഡ് നിരക്കാണ് ഇവിടെ കാണിക്കുന്നത്; കേരളത്തിലെ മിക്ക ജ്വല്ലറികളും ഇത് പിന്തുടരുന്നു.</p>

<h2>ആളുകൾ ചോദിക്കുന്ന ചോദ്യങ്ങൾ</h2>
<div class="faq">{faq_html}</div>
<h2>കൂടുതൽ</h2>
<ul class="list"><li><a href="./">ഇന്നത്തെ കേരള സ്വർണവില</a></li><li><a href="{qa.GRAM}">1 ഗ്രാം 22K സ്വർണവില ഇന്ന്</a></li><li><a href="{qa.WILL}">കേരളത്തിൽ സ്വർണവില കൂടുമോ?</a></li><li><a href="gold-rate-kochi.html">കൊച്ചിയിലെ സ്വർണവില</a></li><li><a href="gold-rate-thrissur.html">തൃശൂരിലെ സ്വർണവില</a></li><li><a href="gold-rate-kozhikode.html">കോഴിക്കോട്ടെ സ്വർണവില</a></li></ul>
<p class="small">വിലകൾ സൂചകമാണ്; സാമ്പത്തിക ഉപദേശമല്ല.</p>"""
    return gm._page(base, gg.PAVAN, title, desc, updated, [_art(base, gg.PAVAN, title, desc, updated), node], "1 പവൻ സ്വർണവില", main)


def will(base, rate, date, updated, days):
    ds = sorted(days.items())
    if len(ds) < 100:
        return None
    s = qa.stats(ds, rate, date)
    ref, hi30, lo30 = s["ref"], s["hi30"], s["lo30"]
    dl, pv = D(date), pg.inr(rate * 8)
    d0 = _date.fromisoformat(date)
    my = f"{pg.MONTHS['ml'][d0.month - 1]} {d0.year}"
    r30 = ref[30]
    p30 = eg._pct(rate, r30[1]) if r30 else ""
    title = f"കേരളത്തിൽ സ്വർണവില കൂടുമോ? കണക്കുകൾ ({my})"
    desc = f"കേരളത്തിൽ സ്വർണവില കൂടുമോ? ഇന്ന് ({dl}) 1 പവൻ ₹{pv}" + (f", 30 ദിവസത്തിൽ {p30}" if p30 else "") + ". കഴിഞ്ഞ 7, 30, 90 ദിവസത്തെ കണക്കുകൾ."

    def trow(n, label):
        r = ref[n]
        if not r:
            return ""
        diff = (rate - r[1]) * 8
        sign = "+" if diff > 0 else "−" if diff < 0 else ""
        amt = "–" if not round(diff) else f"{sign}₹{pg.inr(abs(diff))}"
        return f"<tr><td>{label} ({D(r[0])})</td><td>{R(r[1] * 8)}</td><td>{amt}</td><td>{eg._pct(rate, r[1])}</td></tr>"

    rows = trow(7, "7 ദിവസം മുമ്പ്") + trow(30, "30 ദിവസം മുമ്പ്") + trow(90, "90 ദിവസം മുമ്പ്")
    wk = "".join(f"<tr><td>{D(d_)}</td><td>{R(v * 8)}</td></tr>" for d_, v in s["weeks"])
    if r30:
        sum30 = (f"കഴിഞ്ഞ 30 ദിവസത്തിൽ കേരളത്തിലെ 1 പവൻ വില {R(r30[1] * 8)}-ൽ നിന്ന് ₹{pv} ആയി; "
                 f"{p30.lstrip('+').lstrip('−')} {'കൂടുതൽ' if rate > r30[1] else 'കുറവ്'}." if rate != r30[1] else
                 f"കഴിഞ്ഞ 30 ദിവസത്തിൽ കേരളത്തിലെ 1 പവൻ വില ₹{pv} ആയി തുടരുന്നു.")
    else:
        sum30 = ""
    lead = ("സ്വർണവില കൂടുമോ കുറയുമോ എന്ന് ആർക്കും ഉറപ്പിച്ച് പറയാനാവില്ല; കാരണം കേരളത്തിലെ വില അന്താരാഷ്ട്ര സ്വർണവില, രൂപയുടെ മൂല്യം, ഡിമാൻഡ് എന്നിവയെ ആശ്രയിച്ചാണ്. "
            f"എന്നാൽ വില ഇതുവരെ എങ്ങനെ നീങ്ങി എന്ന് കാണിക്കാം. {dl}-ന് 1 പവൻ (8 ഗ്രാം) 22K സ്വർണത്തിന് ₹{pv}. {sum30}")
    rec_v, off = s["rec_v"], s["off"]
    below = "കുറവാണ്" if off < 0 else "കൂടുതലാണ്"
    bu, bd = s["big_up"], s["big_dn"]
    faqs = [
        ("കേരളത്തിൽ സ്വർണവില കൂടുമോ?",
         f"ഉറപ്പിച്ച് പറയാനാവില്ല. കേരളത്തിലെ വില അന്താരാഷ്ട്ര സ്വർണവില, ഡോളർ-രൂപ നിരക്ക്, ഇറക്കുമതി തീരുവ, പ്രാദേശിക ഡിമാൻഡ് എന്നിവയെ പിന്തുടരുന്നു. "
         f"{dl}-ന് 1 പവൻ 22K സ്വർണത്തിന് ₹{pv}; കഴിഞ്ഞ 30 ദിവസത്തിൽ വില {s['ups']} ദിവസം കൂടുകയും {s['downs']} ദിവസം കുറയുകയും ചെയ്തു."),
        ("നാളെ കേരളത്തിൽ സ്വർണവില കൂടുമോ?",
         "ഓരോ ദിവസത്തെയും ബോർഡ് നിരക്ക് രാവിലെയാണ് പ്രഖ്യാപിക്കുന്നത്; അതിനാൽ നാളത്തെ നിരക്ക് ഇന്ന് അറിയാൻ കഴിയില്ല. പ്രഖ്യാപനം വന്നാലുടൻ ഈ സൈറ്റിൽ പുതിയ നിരക്ക് കാണാം."),
        ("ഒരു ദിവസം സ്വർണവില എത്ര മാറും?",
         f"കഴിഞ്ഞ 30 ദിവസത്തിൽ ഒരു ദിവസം ശരാശരി 1 പവൻ വിലയിൽ ഏകദേശം ₹{pg.inr(s['avg'])} മാറ്റമുണ്ടായി. "
         + (f"ഒരു ദിവസത്തെ ഏറ്റവും വലിയ വർധന ₹{pg.inr(bu[1] * 8)} ({D(bu[0])}), ഏറ്റവും വലിയ കുറവ് ₹{pg.inr(abs(bd[1]) * 8)} ({D(bd[0])})." if bu and bd and bu[1] > 0 and bd[1] < 0 else "")),
        ("ഇപ്പോൾ കേരളത്തിൽ സ്വർണം വാങ്ങാൻ നല്ല സമയമാണോ?",
         "എന്തിനാണ് വാങ്ങുന്നത് എന്നതിനെ ആശ്രയിച്ചിരിക്കും. വിവാഹത്തീയതി ഉറപ്പിച്ചിട്ടുണ്ടെങ്കിൽ പല കുടുംബങ്ങളും വില വ്യതിയാനത്തിന്റെ റിസ്ക് കുറയ്ക്കാൻ പല തവണയായി വാങ്ങും. വിലകൾ സൂചകമാണ്; ഇത് സാമ്പത്തിക ഉപദേശമല്ല."),
        ("കേരളത്തിലെ ഏറ്റവും ഉയർന്ന സ്വർണവില എത്രയാണ്?",
         f"ഞങ്ങളുടെ രേഖകളിലെ ഏറ്റവും ഉയർന്ന 1 പവൻ വില ₹{pg.inr(rec_v * 8)} ആണ് ({D(s['rec_d'])}). ഇന്നത്തെ വില അതിനെക്കാൾ {abs(off):.1f}% {below}."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">ഹോം</a> › സ്വർണവില കൂടുമോ?</p>
<h1>കേരളത്തിൽ സ്വർണവില കൂടുമോ?</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "ml")}
<div class="rate-card"><div><span class="rk">22K 1 പവൻ ഇന്ന്</span><span class="rv">₹{pv}</span></div><div><span class="rk">30 ദിവസം മുമ്പത്തേതിനെക്കാൾ</span><span class="rv">{esc(p30) if p30 else '–'}</span></div></div>

<h2>വില എങ്ങനെ നീങ്ങി</h2>
<div style="overflow-x:auto"><table class="rt"><tr><th>താരതമ്യം</th><th>അന്നത്തെ 1 പവൻ വില</th><th>മാറ്റം</th><th>%</th></tr>{rows}</table></div>

<h2>കഴിഞ്ഞ 30 ദിവസം: കണക്കുകൾ</h2>
<ul class="list">
<li>ഏറ്റവും ഉയർന്ന വില: {R(hi30[1] * 8)} ({D(hi30[0])}). ഏറ്റവും കുറഞ്ഞ വില: {R(lo30[1] * 8)} ({D(lo30[0])}).</li>
<li>ഇന്നത്തെ വില 30 ദിവസത്തെ കുറഞ്ഞ വിലയ്ക്കും ഉയർന്ന വിലയ്ക്കും ഇടയിൽ {s['pos']}% ഉയരത്തിലാണ്.</li>
<li>വില {s['ups']} ദിവസം കൂടി, {s['downs']} ദിവസം കുറഞ്ഞു, {s['flat']} ദിവസം മാറ്റമില്ലാതെ നിന്നു (ഞായറാഴ്ചകളിലും അവധി ദിവസങ്ങളിലും മുൻദിവസത്തെ നിരക്ക് ആവർത്തിക്കും).</li>
<li>ഒരു ദിവസം ശരാശരി 1 പവൻ വിലയിൽ ഏകദേശം ₹{pg.inr(s['avg'])} മാറ്റമുണ്ടായി.</li>
<li>ഞങ്ങളുടെ രേഖകളിലെ ഏറ്റവും ഉയർന്ന 1 പവൻ വില {R(rec_v * 8)} ({D(s['rec_d'])}). ഇന്നത്തെ വില അതിനെക്കാൾ {abs(off):.1f}% {below}.</li>
</ul>

<h2>ആഴ്ച തോറും 1 പവൻ വില</h2>
<table class="rt"><tr><th>തീയതി</th><th>1 പവൻ (22K)</th></tr>{wk}</table>
<p class="small"><a href="../gold-rate-history.html">വില ചരിത്രവും ചാർട്ടും (English)</a> · <a href="../highest-gold-rate-kerala.html">കേരളത്തിലെ ഏറ്റവും ഉയർന്ന സ്വർണവില (English)</a></p>

<h2>കേരളത്തിലെ സ്വർണവില കൂടാനും കുറയാനും കാരണങ്ങൾ</h2>
<ul class="list">
<li><strong>അന്താരാഷ്ട്ര സ്വർണവില.</strong> കേരളത്തിലെ നിരക്ക് തുടങ്ങുന്നത് യുഎസ് ഡോളറിലുള്ള അന്താരാഷ്ട്ര വിലയിൽ നിന്നാണ്. <a href="{gg.G5}">ലണ്ടനിൽ നിന്ന് കേരളത്തിലേക്ക്</a> എന്ന ഗൈഡിൽ ഘട്ടങ്ങൾ വിശദീകരിക്കുന്നു.</li>
<li><strong>രൂപയുടെ മൂല്യം.</strong> ഡോളറിനെതിരെ രൂപ ദുർബലമായാൽ, ഡോളറിലെ വില മാറിയില്ലെങ്കിലും രൂപയിൽ സ്വർണത്തിന് വില കൂടും.</li>
<li><strong>തീരുവയും നികുതിയും.</strong> അടിസ്ഥാന വിലയോടൊപ്പം ഇറക്കുമതി തീരുവ ചേർക്കുന്നതിനാൽ തീരുവ മാറിയാൽ നിരക്കും മാറും.</li>
<li><strong>ഡിമാൻഡ്.</strong> വിവാഹ, ഉത്സവ സീസണുകളിൽ വാങ്ങൽ കൂടും. <a href="{gg.G6}">ഡിമാൻഡ് വിലയെ ബാധിക്കുമോ?</a></li>
<li><strong>ദിവസേനയുള്ള ബോർഡ് തീരുമാനം.</strong> വ്യാപാരി സംഘടന ഓരോ ദിവസവും രാവിലെ നിരക്ക് പ്രഖ്യാപിക്കുന്നു. <a href="../{gg.G1}">നിരക്ക് എങ്ങനെ നിശ്ചയിക്കുന്നു (English)</a></li>
</ul>
<p>ഈ പേജ് ഇതുവരെ സംഭവിച്ചത് മാത്രമാണ് കാണിക്കുന്നത്. ഇത് പ്രവചനമല്ല; മുൻകാല ചലനം ഭാവിയിലെ വില സൂചിപ്പിക്കണമെന്നില്ല.</p>

<h2>ആളുകൾ ചോദിക്കുന്ന ചോദ്യങ്ങൾ</h2>
<div class="faq">{faq_html}</div>
<h2>കൂടുതൽ</h2>
<ul class="list"><li><a href="./">ഇന്നത്തെ കേരള സ്വർണവില</a></li><li><a href="{gg.PAVAN}">1 പവൻ സ്വർണവില ഇന്ന്</a></li><li><a href="{qa.GRAM}">1 ഗ്രാം 22K സ്വർണവില ഇന്ന്</a></li></ul>
<p class="small">വിലകൾ സൂചകമാണ്; സാമ്പത്തിക ഉപദേശമല്ല.</p>"""
    return gm._page(base, qa.WILL, title, desc, updated, [_art(base, qa.WILL, title, desc, updated), node], "സ്വർണവില കൂടുമോ?", main)


def all_pages(base, rate, date, updated, days=None):
    days = days or {}
    out = {"ml/" + qa.GRAM: gram(base, rate, date, updated, days), "ml/" + gg.PAVAN: pavan(base, rate, date, updated, days)}
    w = will(base, rate, date, updated, days)
    if w:
        out["ml/" + qa.WILL] = w
    return out
