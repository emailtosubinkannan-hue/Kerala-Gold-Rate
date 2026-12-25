"""Malayalam versions of the month pages in month_gen (ml/gold-rate-kerala-<month>-<year>.html).
Same numbers as the English pages, all worked out from the daily 22K rates saved in data.json."""
import html
from datetime import timedelta

import guides_ml_gen as gm
import month_gen as mg
import pages_gen as pg

MONTHS_ML = ["ജനുവരി", "ഫെബ്രുവരി", "മാർച്ച്", "ഏപ്രിൽ", "മേയ്", "ജൂൺ", "ജൂലൈ", "ഓഗസ്റ്റ്", "സെപ്റ്റംബർ", "ഒക്ടോബർ", "നവംബർ", "ഡിസംബർ"]
D = lambda d: pg.dlabel(d, "ml")
R = lambda n: "₹" + pg.inr(n)


def esc(s):
    return html.escape(s, quote=True)


def name(ym):
    return f"{MONTHS_ML[int(ym[5:7]) - 1]} {ym[:4]}"


def _signed(n):
    return "–" if round(n) == 0 else ("+" if n > 0 else "−") + "₹" + pg.inr(abs(n))


def _pct(a, b):
    v = abs((a - b) / b * 100)
    return f"{v:.{2 if 0 < v < 0.1 else 1}f}%"


def _table(rows, head, cls="sm"):
    th = "".join(f"<th>{h}</th>" for h in head)
    return f'<div style="overflow-x:auto"><table class="rt {cls}"><tr>{th}</tr>{"".join(rows)}</table></div>'


def build(base, ym, days, rate, date, updated):
    ms = mg.months(days)
    pts = sorted((d, v) for d, v in days.items() if d[:7] == ym)
    allds = sorted(days.items())
    prev_of = {d: allds[i - 1] for i, (d, _) in enumerate(allds) if i > 0}
    vals = [v for _, v in pts]
    first_d, first_v = pts[0]
    last_d, last_v = pts[-1]
    hi_d, hi_v = max(pts, key=lambda x: (x[1], x[0]))
    lo_d, lo_v = min(pts, key=lambda x: (x[1], x[0]))
    avg = sum(vals) / len(vals)
    moves = []
    for d, v in pts:
        p = prev_of.get(d)
        if p and mg._ymd(d) - mg._ymd(p[0]) == timedelta(days=1):
            moves.append((v - p[1], d))
    up = max(moves) if moves else None
    down = min(moves) if moves else None
    label = name(ym)
    partial = ym == date[:7] and len(pts) < mg.pg_month_days(ym)
    sofar = " ഇതുവരെ" if partial else ""
    slug = mg.slug(ym)
    url = base + "ml/" + slug

    title = f"{label} കേരള സ്വർണവില: ദിവസേനയുള്ള 22K പവൻ നിരക്ക്"
    desc = (f"{label} മാസത്തെ കേരള 22K സ്വർണവില{sofar}: പവന് {R(lo_v * 8)} മുതൽ {R(hi_v * 8)} വരെ, ശരാശരി {R(mg._ap(avg))}. "
            f"ഓരോ ദിവസത്തെയും ഗ്രാം, പവൻ വില പട്ടിക.")
    h1 = f"{label} മാസത്തെ കേരള സ്വർണവില"
    trend = "കൂടി" if last_v > first_v else "കുറഞ്ഞു" if last_v < first_v else "മാറ്റമില്ലാതെ തുടർന്നു"
    lead = (f"{label} മാസത്തിൽ{sofar} കേരളത്തിലെ 22K സ്വർണവില ഏറ്റവും കുറഞ്ഞത് {D(lo_d)}-ന് പവന് {R(lo_v * 8)}, ഏറ്റവും കൂടിയത് {D(hi_d)}-ന് "
            f"പവന് {R(hi_v * 8)}. ശരാശരി പവന് {R(mg._ap(avg))}. "
            + (f"{D(first_d)}-ലെ {R(first_v * 8)}-ൽ നിന്ന് {D(last_d)}-ന് {R(last_v * 8)} ആയി; വില {_pct(last_v, first_v) + ' ' if last_v != first_v else ''}{trend}." if len(pts) > 1 else ""))

    rows = [("തുടക്കം", D(first_d), first_v), ("ഏറ്റവും പുതിയ നിരക്ക്" if partial else "അവസാനം", D(last_d), last_v),
            ("ഏറ്റവും ഉയർന്ന വില", D(hi_d), hi_v), ("ഏറ്റവും കുറഞ്ഞ വില", D(lo_d), lo_v)]
    sum_rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{R(v)}</td><td>{R(v * 8)}</td></tr>" for a, b, v in rows)
    sum_rows += f"<tr><td>ശരാശരി</td><td>{len(pts)} ദിവസം</td><td>{R(avg)}</td><td>{R(mg._ap(avg))}</td></tr>"
    if up and down:
        sum_rows += (f"<tr><td>ഒറ്റദിവസത്തെ വലിയ വർധന</td><td>{D(up[1])}</td><td>{_signed(up[0])}</td><td>{_signed(up[0] * 8)}</td></tr>"
                     f"<tr><td>ഒറ്റദിവസത്തെ വലിയ കുറവ്</td><td>{D(down[1])}</td><td>{_signed(down[0])}</td><td>{_signed(down[0] * 8)}</td></tr>")
    day_rows = []
    for d, v in reversed(pts):
        p = prev_of.get(d)
        ch = "–" if not p or mg._ymd(d) - mg._ymd(p[0]) != timedelta(days=1) else _signed(v - p[1])
        day_rows.append(f"<tr><td>{D(d)}</td><td>{R(v)}</td><td>{R(v * 8)}</td><td>{ch}</td></tr>")

    def _dsent(d, v):
        p = prev_of.get(d)
        dl = f"{int(d[8:10])} {MONTHS_ML[int(d[5:7]) - 1]} {d[:4]}"
        t = f"{dl}-ലെ കേരള സ്വർണവില: 22K ഗ്രാമിന് {R(v)}, പവന് (8 ഗ്രാം) {R(v * 8)}"
        if p and mg._ymd(d) - mg._ymd(p[0]) == timedelta(days=1):
            df = v - p[1]
            t += (f"; തലേദിവസത്തേക്കാൾ ഗ്രാമിന് {R(df)} കൂടി." if df > 0 else
                  f"; തലേദിവസത്തേക്കാൾ ഗ്രാമിന് {R(-df)} കുറഞ്ഞു." if df < 0 else "; തലേദിവസത്തെ അതേ വില.")
        else:
            t += "."
        return t

    _ds = [_dsent(d, v) for d, v in reversed(pts)]
    day_list = '<ul class="list daylist">' + "".join(f"<li>{esc(x)}</li>" for x in _ds[:7]) + "</ul>"
    if len(_ds) > 7:
        day_list += (f'<div class="faq"><details><summary>{esc(label)}: മുൻ ദിവസങ്ങൾ കാണുക</summary>'
                     f'<ul class="list daylist">{"".join(f"<li>{esc(x)}</li>" for x in _ds[7:])}</ul></details></div>')
    day_html = f"<h2>{esc(label)}: ദിവസംതോറുമുള്ള കേരള സ്വർണവില</h2>{day_list}"

    # how the month unfolded
    ups = sum(1 for m_, _ in moves if m_ > 0)
    downs = sum(1 for m_, _ in moves if m_ < 0)
    flats = sum(1 for m_, _ in moves if m_ == 0)

    def streak(sign):
        best = cur = 0
        for m_, _ in sorted(moves, key=lambda x: x[1]):
            cur = cur + 1 if (m_ > 0 if sign > 0 else m_ < 0) else 0
            best = max(best, cur)
        return best

    rise_run, fall_run = streak(1), streak(-1)
    wrows = []
    for a, b in ((1, 7), (8, 14), (15, 21), (22, 31)):
        seg = [(d, v) for d, v in pts if a <= int(d[8:10]) <= b]
        if seg:
            last_day = int(seg[-1][0][8:10])
            f0, l0 = seg[0][1], seg[-1][1]
            nominal = min(b, mg.pg_month_days(ym))
            cur = ym == date[:7] and last_day < nominal
            wrows.append(f"<tr><td>{a}–{last_day if (b == 31 or cur) else nominal}{' (ഇതുവരെ)' if cur else ''}</td><td>{R(f0 * 8)}</td><td>{R(l0 * 8)}</td><td>{_signed((l0 - f0) * 8)}</td>"
                         f"<td>{R(mg._ap(sum(v for _, v in seg) / len(seg)))}</td></tr>")
    month_avg = {m_: sum(v for d, v in allds if d[:7] == m_) / sum(1 for d, v in allds if d[:7] == m_) for m_ in ms}
    rank = sorted(month_avg, key=lambda m_: -month_avg[m_]).index(ym) + 1
    prev_ym = ms[ms.index(ym) - 1] if ms.index(ym) > 0 else None
    paras = []
    if len(pts) > 1:
        p1 = f"രേഖപ്പെടുത്തിയ {len(pts)} ദിവസത്തിൽ{sofar} വില {ups} ദിവസം കൂടി, {downs} ദിവസം കുറഞ്ഞു, {flats} ദിവസം മാറ്റമില്ലാതെ നിന്നു."
        if rise_run > 1 or fall_run > 1:
            bits = []
            if rise_run > 1:
                bits.append(f"തുടർച്ചയായി {rise_run} ദിവസം വില കൂടിയതാണ് ഏറ്റവും നീണ്ട വർധന")
            if fall_run > 1:
                bits.append(f"തുടർച്ചയായി {fall_run} ദിവസം കുറഞ്ഞതാണ് ഏറ്റവും നീണ്ട ഇടിവ്")
            p1 += " " + "; ".join(bits) + "."
        paras.append(p1)
    if prev_ym:
        pa = month_avg[prev_ym]
        paras.append(f"{label} മാസത്തെ ശരാശരി പവൻ വില {R(mg._ap(avg))} ആണ്; {name(prev_ym)} മാസത്തെ ശരാശരിയായ {R(mg._ap(pa))}-നേക്കാൾ "
                     f"{_pct(avg, pa)} {'കൂടുതൽ' if avg > pa else 'കുറവ്' if avg < pa else 'ഒപ്പം'}.")
    if len(ms) > 2:
        paras.append(f"ഈ സൈറ്റിൽ സൂക്ഷിച്ചിരിക്കുന്ന {len(ms)} മാസങ്ങളിൽ ശരാശരി വിലയിൽ {label} {rank}-ാം സ്ഥാനത്താണ് (1 എന്നാൽ ഏറ്റവും ഉയർന്ന വില).")
    story = ""
    if len(pts) > 1:
        story = (f"<h2>{esc(label)}: വില എങ്ങനെ മാറി</h2>" + "".join(f"<p>{esc(x)}</p>" for x in paras)
                 + _table(wrows, ["തീയതികൾ", "തുടക്കം (പവന്)", "അവസാനം (പവന്)", "മാറ്റം", "ശരാശരി (പവന്)"])
                 + '<p class="small">ഓരോ ഭാഗത്തെയും ആദ്യത്തെയും അവസാനത്തെയും രേഖപ്പെടുത്തിയ 22K വിലകളാണ് (പവൻ = 8 ഗ്രാം). ശരാശരി ഓരോ ദിവസത്തെയും ഒരു ബോർഡ് നിരക്ക് ഉപയോഗിച്ചാണ്; പവൻ ശരാശരി = ഗ്രാം ശരാശരി (പൂർണ രൂപയിൽ) × 8.</p>')
    faqs = [
        (f"{label} മാസത്തെ ഏറ്റവും കൂടിയ കേരള സ്വർണവില എത്ര?", f"{label} മാസത്തിൽ{sofar} 22K സ്വർണത്തിന്റെ ഏറ്റവും കൂടിയ വില {D(hi_d)}-ന് പവന് {R(hi_v * 8)} (ഗ്രാമിന് {R(hi_v)}) ആയിരുന്നു."),
        (f"{label} മാസത്തെ ഏറ്റവും കുറഞ്ഞ കേരള സ്വർണവില എത്ര?", f"{label} മാസത്തിൽ{sofar} 22K സ്വർണത്തിന്റെ ഏറ്റവും കുറഞ്ഞ വില {D(lo_d)}-ന് പവന് {R(lo_v * 8)} (ഗ്രാമിന് {R(lo_v)}) ആയിരുന്നു."),
        (f"{label} മാസത്തെ ശരാശരി സ്വർണവില എത്ര?", f"രേഖപ്പെടുത്തിയ {len(pts)} ദിവസത്തെ ശരാശരി 22K വില പവന് {R(mg._ap(avg))} (ഗ്രാമിന് {R(avg)}) ആണ്."),
    ]
    node = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)

    cal = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><rect x="4" y="5" width="16" height="15" rx="3"/><path d="M8 3v4M16 3v4M4 10h16"/></svg>')
    arr = ('<svg class="da" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>')
    other = "".join(f'<a class="dc" href="{mg.slug(m)}"><span class="dp">{cal}</span>{arr}<span class="dn">{esc(name(m))}</span><span class="sr"> സ്വർണവില</span><span class="dt">ദിവസ നിരക്ക്</span></a>'
                    for m in reversed(ms) if m != ym)
    main = f"""<p class="crumb"><a href="./">ഹോം</a> › <a href="../gold-rate-history.html">വില ചരിത്രം</a></p>
<h1>{esc(h1)}</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "ml")}
<p class="small"><a href="../{slug}" hreflang="en-IN" lang="en-IN">Read this page in English</a></p>

<h2>{esc(label)} ഒറ്റനോട്ടത്തിൽ</h2>
{_table([sum_rows], ["", "തീയതി", "ഗ്രാമിന്", "പവന്"])}
<p class="small">22K സ്വർണം, AKGSMA ബോർഡ് നിരക്ക്. ഒരു പവൻ 8 ഗ്രാമാണ്. പണിക്കൂലി, ജിഎസ്ടി, ഹാൾമാർക്കിങ് എന്നിവ അധികമാണ്.</p>

{story}

<h2>{esc(label)}: ദിവസേനയുള്ള കേരള സ്വർണവില</h2>
{_table(day_rows, ["തീയതി", "ഗ്രാമിന്", "പവന്", "ഗ്രാമിന് മാറ്റം"], "sm m")}

{day_html}

<h2>{esc(label)}: സാധാരണ ചോദ്യങ്ങൾ</h2>
<div class="faq">{faq_html}</div>

<div class="box"><a class="btn" href="./">ഇന്നത്തെ സ്വർണവില കാണുക</a><p class="small">22K, 24K, 18K തത്സമയ നിരക്കുകൾ, ചാർട്ടുകൾ, ആഭരണ വില കാൽക്കുലേറ്റർ.</p></div>

<section class="blk b-dist" id="months" aria-labelledby="s-mon"><h2 id="s-mon">മറ്റ് മാസങ്ങൾ</h2><p class="dsub">കേരള സ്വർണവില, മാസംതോറും</p><div class="dg">{other}</div></section>
<p class="small">വിലകൾ സൂചകമാണ്; ജ്വല്ലറിയിലെ അന്തിമ വില വ്യത്യാസപ്പെടാം. സാമ്പത്തിക ഉപദേശമല്ല. എല്ലാ മാസങ്ങളും ഒരു പട്ടികയിൽ: <a href="../gold-rate-history.html">കേരള സ്വർണവില ചരിത്രം</a> (English).</p>"""
    return gm._page(base, slug, title, desc, updated, [node], label, main)


def all_pages(base, rate, date, updated, days):
    return {"ml/" + mg.slug(ym): build(base, ym, days, rate, date, updated) for ym in mg.months(days)}
