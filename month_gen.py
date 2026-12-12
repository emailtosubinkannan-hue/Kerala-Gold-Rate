"""Builds one page per month, e.g. gold-rate-kerala-november-2026.html, from the daily 22K rates saved in data.json."""
import html
import json
from datetime import date as _date, timedelta

import pages_gen as pg

MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MIN_DAYS = 7  # a month page needs at least this many saved days

HEADER = ('<header class="top"><div class="top-in"><a class="brand" href="./"><img src="logo-mark.svg" width="30" height="30" alt="">'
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
    return f"{(a - b) / b * 100:+.1f}%".replace("-", "−")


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
            f"average ₹{pg.inr(avg * 8)}. Daily table per gram and pavan.")
    h1 = f"Kerala Gold Rate in {label}"
    trend = "rose" if last_v > first_v else "fell" if last_v < first_v else "ended where it started"
    lead = (f"In {label} the Kerala 22K gold rate{so_far} ranged from ₹{pg.inr(lo_v * 8)} per pavan on {pg.dlabel(lo_d, 'en')} "
            f"to ₹{pg.inr(hi_v * 8)} per pavan on {pg.dlabel(hi_d, 'en')}, averaging ₹{pg.inr(avg * 8)}. "
            + (f"The rate {trend}" + (f" by {_pct(last_v, first_v).lstrip('+−')}" if last_v != first_v else "")
               + f", from ₹{pg.inr(first_v * 8)} on {pg.dlabel(first_d, 'en')} to ₹{pg.inr(last_v * 8)} on {pg.dlabel(last_d, 'en')}." if len(pts) > 1 else ""))
    rows = [
        ("Opening", pg.dlabel(first_d, "en"), first_v),
        ("Latest" if partial else "Closing", pg.dlabel(last_d, "en"), last_v),
        ("Highest", pg.dlabel(hi_d, "en"), hi_v),
        ("Lowest", pg.dlabel(lo_d, "en"), lo_v),
    ]
    sum_rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>₹{pg.inr(v)}</td><td>₹{pg.inr(v * 8)}</td></tr>" for a, b, v in rows)
    sum_rows += f"<tr><td>Average</td><td>{len(pts)} days</td><td>₹{pg.inr(avg)}</td><td>₹{pg.inr(avg * 8)}</td></tr>"
    if up and down:
        sum_rows += (f"<tr><td>Biggest one-day rise</td><td>{pg.dlabel(up[1], 'en')}</td><td>{_signed(up[0])}</td><td>{_signed(up[0] * 8)}</td></tr>"
                     f"<tr><td>Biggest one-day fall</td><td>{pg.dlabel(down[1], 'en')}</td><td>{_signed(down[0])}</td><td>{_signed(down[0] * 8)}</td></tr>")
    day_rows = []
    for d, v in reversed(pts):
        p = prev_of.get(d)
        ch = "–" if not p or _ymd(d) - _ymd(p[0]) != timedelta(days=1) else _signed(v - p[1])
        day_rows.append(f"<tr><td>{pg.dlabel(d, 'en')}</td><td>₹{pg.inr(v)}</td><td>₹{pg.inr(v * 8)}</td><td>{ch}</td></tr>")

    def table(rws, head, cls="sm"):
        th = "".join(f"<th>{h}</th>" for h in head)
        return f'<div style="overflow-x:auto"><table class="rt {cls}"><tr>{th}</tr>{"".join(rws)}</table></div>'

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
    ]}
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    head = [
        '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{esc(title)}</title>", f'<meta name="description" content="{esc(desc)}">',
        f'<link rel="canonical" href="{url}">',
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
    other = "".join(f'<a class="dc" href="{slug(m)}"><span class="dp">{cal}</span>{arr}<span class="dn">{esc(name(m))}</span><span class="dt">Daily rates</span></a>' for m in reversed(ms) if m != ym)
    body = f"""{HEADER}
<main class="page">
<p class="crumb"><a href="./">Home</a> › <a href="gold-rate-history.html">Gold rate history</a></p>
<h1>{esc(h1)}</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>{esc(label)} at a glance</h2>
{table([sum_rows], ["", "Date", "Per gram", "Per pavan"])}
<p class="small">22K gold, AKGSMA board rate. One pavan is 8 grams. Making charges, GST and hallmarking are extra.</p>

<h2>Daily Kerala gold rate, {esc(label)}</h2>
{table(day_rows, ["Date", "Per gram", "Per pavan", "Change per gram"], "sm m")}
{nav_html}

<div class="box"><a class="btn" href="./">See today's gold rate</a><p class="small">Live 22K, 24K and 18K rates, charts and the jewellery price calculator.</p></div>

<section class="blk b-dist" id="months" aria-labelledby="s-mon"><h2 id="s-mon">Other months</h2><p class="dsub">Kerala gold rate, month by month</p><div class="dg">{other}</div></section>
<p class="small">All months in one table, with a free CSV download: <a href="gold-rate-history.html">Kerala gold rate history</a>. Rates are indicative; your jeweller's final price can differ.</p>
</main>
{FOOTER}"""
    return '<!doctype html>\n<html lang="en-IN">\n<head>\n' + "\n".join(head) + f"\n</head>\n<body>\n{body}\n</body>\n</html>\n"


def pg_month_days(ym):
    y, m = int(ym[:4]), int(ym[5:7])
    nxt = _date(y + (m == 12), m % 12 + 1, 1)
    return (nxt - _date(y, m, 1)).days


def all_pages(base, rate, date, updated, days):
    return {slug(ym): build(base, ym, days, rate, date, updated) for ym in months(days)}
