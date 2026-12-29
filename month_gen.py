"""Builds one page per month, e.g. gold-rate-kerala-november-2026.html, from the daily 22K rates saved in data.json."""
import html
import ratecalc as rc
import json
from datetime import date as _date, timedelta

import os
import pages_gen as pg

MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MIN_DAYS = 7  # a month page needs at least this many saved days

HEADER = ('<header class="top"><div class="top-in"><a class="brand" href="./"><img src="logo-mark.svg" width="30" height="30" alt="Kerala Gold Rate logo">'
          '<span>Kerala Gold Rate</span></a><nav aria-label="Pages"><a href="./">Home</a><a href="about.html">About</a>'
          '<a href="contact.html">Contact</a><a href="privacy.html">Privacy</a></nav></div><div class="zari" aria-hidden="true"></div></header>')
FOOTER = ('<footer><div class="foot-in"><p>Kerala Gold Rate is an independent, free site with no ads. Not financial advice. '
          '<a href="about.html">About</a> · <a href="contact.html">Contact</a> · <a href="privacy.html">Privacy</a> · '
          '<a href="widget.html">Website widget</a> · <a href="https://www.instagram.com/keralagoldrates.in/" rel="me noopener" target="_blank">Instagram</a></p></div></footer>')


def esc(s):
    return html.escape(s, quote=True)


def _ymd(s):
    y, m, d = s.split("-")
    return _date(int(y), int(m), int(d))


def name(ym):
    y, m = ym.split("-")
    return f"{MONTHS_LONG[int(m) - 1]} {y}"


def slug(ym):
    y, m = ym.split("-")
    return f"gold-rate-kerala-{MONTHS_LONG[int(m) - 1].lower()}-{y}.html"


def _pct(a, b):
    v = (a - b) / b * 100
    d = 2 if 0 < abs(v) < 0.1 else 1  # a tiny move shows as +0.04%, not "0.0%"
    return f"{v:+.{d}f}%".replace("-", "−")


def _ap(avg_gram):
    """Per-pavan figure for an average: round the per-gram average once, then x 8 (same policy as ratecalc)."""
    return rc._half_up(avg_gram) * 8


def _signed(n):
    return "–" if n == 0 else ("+" if n > 0 else "−") + "₹" + pg.inr(abs(n))


def months(days):
    """Months that have enough saved days, oldest first."""
    count = {}
    for d in days:
        count[d[:7]] = count.get(d[:7], 0) + 1
    return [ym for ym in sorted(count) if count[ym] >= MIN_DAYS]


def page_urls(base, days):
    return [base + slug(ym) for ym in months(days)]


def link_list(days, newest_first=True):
    ms = months(days)
    if newest_first:
        ms = ms[::-1]
    return "".join(f'<li><a href="{slug(ym)}">{esc(name(ym))}</a></li>' for ym in ms)


def intraday(ym, label):
    """Table of the days in this month when the 22K rate changed within the day (morning / afternoon / evening)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json"), encoding="utf-8") as f:
        slots = json.load(f).get("slots", {})
    rows = []
    for d in sorted(slots, reverse=True):
        s = slots[d]
        if d[:7] != ym or len({s[k] for k in ("m", "a", "e") if s.get(k)}) < 2:
            continue
        cells = "".join(f"<td>₹{pg.inr(s[k] * 8)}</td>" if s.get(k) else "<td>–</td>" for k in ("m", "a", "e"))
        rows.append(f"<tr><td>{pg.dlabel(d, 'en')}</td>{cells}</tr>")
    if not rows:
        return ""
    return (f'<h2>Days the gold rate changed within the day, {esc(label)}</h2>'
            '<div style="overflow-x:auto"><table class="rt sm m"><tr><th>Date</th><th>Morning</th><th>Afternoon</th><th>Evening</th></tr>'
            + "".join(rows) + '</table></div><p class="small">22K price per pavan (8 g), as recorded by this site. Records within the day start on 27 November 2026.</p>')


def build(base, ym, days, rate, date, updated):
    ms = months(days)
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
        if p and _ymd(d) - _ymd(p[0]) == timedelta(days=1):
            moves.append((v - p[1], d))
    up = max(moves) if moves else None
    down = min(moves) if moves else None
    label = name(ym)
    partial = ym == date[:7] and len(pts) < pg_month_days(ym)
    so_far = " so far" if partial else ""
    url = base + slug(ym)
    title = f"Kerala Gold Rate {label}: Daily 22K Rate per Pavan"
    desc = (f"Kerala 22K gold rate for each day of {label}{so_far}: ₹{pg.inr(lo_v * 8)} to ₹{pg.inr(hi_v * 8)} per pavan, "
            f"average ₹{pg.inr(_ap(avg))}. Daily table per gram and pavan.")
    h1 = f"Kerala Gold Rate in {label}"
    trend = "rose" if last_v > first_v else "fell" if last_v < first_v else "ended where it started"
    lead = (f"In {label} the Kerala 22K gold rate{so_far} ranged from ₹{pg.inr(lo_v * 8)} per pavan on {pg.dlabel(lo_d, 'en')} "
            f"to ₹{pg.inr(hi_v * 8)} per pavan on {pg.dlabel(hi_d, 'en')}, averaging ₹{pg.inr(_ap(avg))}. "
            + (f"The rate {trend}" + (f" by {_pct(last_v, first_v).lstrip('+−')}" if last_v != first_v else "")
               + f", from ₹{pg.inr(first_v * 8)} on {pg.dlabel(first_d, 'en')} to ₹{pg.inr(last_v * 8)} on {pg.dlabel(last_d, 'en')}." if len(pts) > 1 else ""))
    rows = [
        ("Opening", pg.dlabel(first_d, "en"), first_v),
        ("Latest" if partial else "Closing", pg.dlabel(last_d, "en"), last_v),
        ("Highest", pg.dlabel(hi_d, "en"), hi_v),
        ("Lowest", pg.dlabel(lo_d, "en"), lo_v),
    ]
    sum_rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>₹{pg.inr(v)}</td><td>₹{pg.inr(v * 8)}</td></tr>" for a, b, v in rows)
    sum_rows += f"<tr><td>Average</td><td>{len(pts)} days</td><td>₹{pg.inr(avg)}</td><td>₹{pg.inr(_ap(avg))}</td></tr>"
    if up and down:
        sum_rows += (f"<tr><td>Biggest one-day rise</td><td>{pg.dlabel(up[1], 'en')}</td><td>{_signed(up[0])}</td><td>{_signed(up[0] * 8)}</td></tr>"
                     f"<tr><td>Biggest one-day fall</td><td>{pg.dlabel(down[1], 'en')}</td><td>{_signed(down[0])}</td><td>{_signed(down[0] * 8)}</td></tr>")
    day_rows = []
    for d, v in reversed(pts):
        p = prev_of.get(d)
        ch = "–" if not p or _ymd(d) - _ymd(p[0]) != timedelta(days=1) else _signed(v - p[1])
        day_rows.append(f"<tr><td>{pg.dlabel(d, 'en')}</td><td>₹{pg.inr(v)}</td><td>₹{pg.inr(v * 8)}</td><td>{ch}</td></tr>")

    def _dsent(d, v):
        p = prev_of.get(d)
        dl = f"{int(d[8:10])} {MONTHS_LONG[int(d[5:7]) - 1]} {d[:4]}"
        t = f"Gold rate in Kerala on {dl}: 22K ₹{pg.inr(v)} per gram and ₹{pg.inr(v * 8)} per pavan (8 g)"
        if p and _ymd(d) - _ymd(p[0]) == timedelta(days=1):
            df = v - p[1]
            t += (f", up ₹{pg.inr(df)} per gram from the previous day." if df > 0 else
                  f", down ₹{pg.inr(-df)} per gram from the previous day." if df < 0 else ", unchanged from the previous day.")
        else:
            t += "."
        return t

    _ds = [_dsent(d, v) for d, v in reversed(pts)]
    day_list = "<ul class=\"list daylist\">" + "".join(f"<li>{esc(x)}</li>" for x in _ds[:7]) + "</ul>"
    if len(_ds) > 7:
        day_list += (f'<div class="faq"><details><summary>Show earlier days of {esc(label)}</summary>'
                     f'<ul class="list daylist">{"".join(f"<li>{esc(x)}</li>" for x in _ds[7:])}</ul></details></div>')
    day_html = f"<h2>Kerala gold rate day by day in {esc(label)}</h2>{day_list}"

    def table(rws, head, cls="sm"):
        th = "".join(f"<th>{h}</th>" for h in head)
        return f'<div style="overflow-x:auto"><table class="rt {cls}"><tr>{th}</tr>{"".join(rws)}</table></div>'

    # ---- how the month unfolded (all numbers computed from the saved daily rates)
    ups = sum(1 for m_, _ in moves if m_ > 0)
    downs = sum(1 for m_, _ in moves if m_ < 0)
    flats = sum(1 for m_, _ in moves if m_ == 0)

    def _streak(sign):
        best = cur = 0
        for m_, _ in sorted(moves, key=lambda x: x[1]):
            cur = cur + 1 if (m_ > 0 if sign > 0 else m_ < 0) else 0
            best = max(best, cur)
        return best

    rise_run, fall_run = _streak(1), _streak(-1)
    wk = []
    for a, b in ((1, 7), (8, 14), (15, 21), (22, 31)):
        seg = [(d, v) for d, v in pts if a <= int(d[8:10]) <= b]
        if seg:
            wk.append((a, b, seg))
    wrows = []
    for a, b, seg in wk:
        lastday = int(seg[-1][0][8:10])
        nominal = min(b, pg_month_days(ym))
        cur = ym == date[:7] and lastday < nominal      # current month, week not finished: say so, do not imply future days
        rng = f"{a}–{lastday if (b == 31 or cur) else nominal} {MONTHS_LONG[int(ym[5:7]) - 1][:3]}" + (" (so far)" if cur else "")
        f0, l0 = seg[0][1], seg[-1][1]
        wrows.append(f"<tr><td>{rng}</td><td>₹{pg.inr(f0 * 8)}</td><td>₹{pg.inr(l0 * 8)}</td><td>{_signed((l0 - f0) * 8) if l0 != f0 else '–'}</td><td>₹{pg.inr(_ap(sum(v for _, v in seg) / len(seg)))}</td></tr>")
    month_avg = {m_: sum(v for d, v in allds if d[:7] == m_) / sum(1 for d, v in allds if d[:7] == m_) for m_ in ms}
    rank_hi = sorted(month_avg, key=lambda m_: -month_avg[m_]).index(ym) + 1
    prev_ym = ms[ms.index(ym) - 1] if ms.index(ym) > 0 else None
    story_p = []
    if len(pts) > 1:
        sp = f"Across {len(pts)} saved days{so_far}, the rate went up on {ups} {'day' if ups == 1 else 'days'}, down on {downs} and was unchanged on {flats}."
        if rise_run > 1 or fall_run > 1:
            sp += " The longest unbroken run was " + " and ".join(
                x for x in ((f"{rise_run} days of rises" if rise_run > 1 else ""), (f"{fall_run} days of falls" if fall_run > 1 else "")) if x) + "."
        story_p.append(sp)
    if prev_ym:
        pa = month_avg[prev_ym]
        story_p.append(f"The {label} average of ₹{pg.inr(_ap(avg))} per pavan is {_pct(avg, pa).lstrip('+−').replace('%', '%')} "
                       f"{'above' if avg > pa else 'below' if avg < pa else 'level with'} the {name(prev_ym)} average of ₹{pg.inr(_ap(pa))}.")
    if len(ms) > 2:
        story_p.append(f"Of the {len(ms)} months saved on this site, {label} ranks number {rank_hi} by average rate (1 is the highest).")
    story_html = ""
    if len(pts) > 1:
        story_html = (f"<h2>How the rate moved in {esc(label)}</h2>" + "".join(f"<p>{esc(x)}</p>" for x in story_p)
                      + table(wrows, ["Days", "Start (per pavan)", "End (per pavan)", "Change", "Average (per pavan)"])
                      + '<p class="small">Start and end are the first and last saved 22K rates in each part of the month, per pavan (8 g). Averages use one saved 22K board rate per day, not intraday readings; the per-pavan average is the per-gram average, rounded to whole rupees, times 8.</p>')
    faqs = [
        (f"What was the highest Kerala gold rate in {label}?",
         f"The highest 22K rate{so_far} was ₹{pg.inr(hi_v * 8)} per pavan (₹{pg.inr(hi_v)} per gram) on {pg.dlabel(hi_d, 'en')}."),
        (f"What was the lowest Kerala gold rate in {label}?",
         f"The lowest 22K rate{so_far} was ₹{pg.inr(lo_v * 8)} per pavan (₹{pg.inr(lo_v)} per gram) on {pg.dlabel(lo_d, 'en')}."),
        (f"What was the average Kerala gold rate in {label}?",
         f"Across {len(pts)} saved days{so_far}, the average 22K rate was ₹{pg.inr(_ap(avg))} per pavan (₹{pg.inr(avg)} per gram)."),
    ]
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)

    i = ms.index(ym)
    nav = []
    if i > 0:
        nav.append(f'<a href="{slug(ms[i - 1])}">← {esc(name(ms[i - 1]))}</a>')
    if i < len(ms) - 1:
        nav.append(f'<a href="{slug(ms[i + 1])}">{esc(name(ms[i + 1]))} →</a>')
    nav_html = f'<p class="mnav">{" · ".join(nav)}</p>' if nav else ""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": "en-IN",
         "dateModified": updated, "isBasedOn": pg.BASED_ON, "isPartOf": {"@type": "WebSite", "url": base, "name": "Kerala Gold Rate"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Kerala Gold Rate", "item": base},
            {"@type": "ListItem", "position": 2, "name": "Gold rate history", "item": base + "gold-rate-history.html"},
            {"@type": "ListItem", "position": 3, "name": label, "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
    ]}
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    head = [
        '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{esc(title)}</title>", f'<meta name="description" content="{esc(desc)}">',
        f'<link rel="canonical" href="{url}">',
        f'<link rel="alternate" hreflang="en-IN" href="{url}">', f'<link rel="alternate" hreflang="ml-IN" href="{base}ml/{slug(ym)}">', f'<link rel="alternate" hreflang="x-default" href="{url}">',
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">',
        '<meta name="theme-color" content="#0E3B2E">',
        '<meta property="og:type" content="website">', '<meta property="og:site_name" content="Kerala Gold Rate">',
        f'<meta property="og:title" content="{esc(title)}">', f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{base}img/rate-kerala.jpg">', '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">', '<meta property="og:image:alt" content="Kerala gold rate today: 22K gold price per pavan and per gram">', f'<meta name="twitter:image" content="{base}img/rate-kerala.jpg">',
        '<meta property="og:locale" content="en_IN">', f'<meta property="og:updated_time" content="{esc(updated)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">', '<link rel="apple-touch-icon" href="apple-touch-icon.png">',
        '<link rel="stylesheet" href="pages.css">', '<script src="bg.js" defer></script>', f'<script type="application/ld+json">{ld_json}</script>',
    ]
    cal = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><rect x="4" y="5" width="16" height="15" rx="3"/><path d="M8 3v4M16 3v4M4 10h16"/></svg>')
    arr = ('<svg class="da" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>')
    other = "".join(f'<a class="dc" href="{slug(m)}"><span class="dp">{cal}</span>{arr}<span class="sr">Kerala gold rate </span><span class="dn">{esc(name(m))}</span><span class="dt">Daily rates</span></a>' for m in reversed(ms) if m != ym)
    blog_note = ('<p class="small">Analysis: <a href="blog/why-kerala-gold-rate-fell-november-2026.html">why the Kerala gold rate fell in November 2026</a>.</p>'
                 if ym == "2026-11" else "")
    body = f"""{HEADER}
<main class="page">
<p class="crumb"><a href="./">Home</a> › <a href="gold-rate-history.html">Gold rate history</a></p>
<h1>{esc(h1)}</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}
<p class="small"><a href="ml/{slug(ym)}" hreflang="ml-IN" lang="ml">മലയാളത്തിൽ വായിക്കുക</a></p>

<h2>{esc(label)} at a glance</h2>
{table([sum_rows], ["", "Date", "Per gram", "Per pavan"])}
<p class="small">22K gold, AKGSMA board rate. One pavan is 8 grams. Making charges, GST and hallmarking are extra.</p>

{story_html}

<h2>Daily Kerala gold rate, {esc(label)}</h2>
{table(day_rows, ["Date", "Per gram", "Per pavan", "Change per gram"], "sm m")}

{intraday(ym, label)}
{day_html}
{nav_html}

<h2>{esc(label)}: common questions</h2>
<div class="faq">{faq_html}</div>

<div class="box"><a class="btn" href="./">See today's gold rate</a><p class="small">Live 22K, 24K and 18K rates, charts and the jewellery price calculator.</p></div>

<section class="blk b-dist" id="months" aria-labelledby="s-mon"><h2 id="s-mon">Other months</h2><p class="dsub">Kerala gold rate, month by month</p><div class="dg">{other}</div></section>
{blog_note}<p class="small">All months in one table, with a free CSV download: <a href="gold-rate-history.html">Kerala gold rate history</a>. Rates are indicative; your jeweller's final price can differ.</p>
</main>
{FOOTER}"""
    return '<!doctype html>\n<html lang="en-IN">\n<head>\n' + "\n".join(head) + f"\n</head>\n<body>\n{body}\n</body>\n</html>\n"


def pg_month_days(ym):
    y, m = int(ym[:4]), int(ym[5:7])
    nxt = _date(y + (m == 12), m % 12 + 1, 1)
    return (nxt - _date(y, m, 1)).days


def all_pages(base, rate, date, updated, days):
    return {slug(ym): build(base, ym, days, rate, date, updated) for ym in months(days)}
