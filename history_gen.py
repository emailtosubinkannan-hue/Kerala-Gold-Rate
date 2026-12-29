"""Builds gold-rate-history.html: Kerala 22K price history from the saved daily rates in data.json."""
import html
import ratecalc as rc
import json
from datetime import date as _date, timedelta

import pages_gen as pg
import month_gen

MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
SLUG = "gold-rate-history.html"
CSV = "gold-rate-kerala.csv"


def esc(s):
    return html.escape(s, quote=True)


def _ymd(s):
    y, m, d = s.split("-")
    return _date(int(y), int(m), int(d))


def _pct(a, b):
    return f"{(a - b) / b * 100:+.1f}%".replace("-", "−")


def csv(days):
    """Every saved day as a CSV file that anyone can download and use."""
    lines = ["date,22k_per_gram_inr,22k_per_pavan_inr,24k_per_gram_inr,18k_per_gram_inr"]
    board_day = rc.board18()[0]
    for d, v in sorted(days.items()):
        g18 = rc.gram(v, 18) if d == board_day else rc.computed(v, 18)
        lines.append(f"{d},{v},{v * 8},{rc.gram(v, 24)},{g18}")
    return "\n".join(lines) + "\n"


def chart(ds):
    """Inline SVG line chart of every saved 22K per-gram rate, spaced by date."""
    W, H, L, R, T, B = 340, 200, 46, 8, 10, 24
    d0, span = _ymd(ds[0][0]), max(1, (_ymd(ds[-1][0]) - _ymd(ds[0][0])).days)
    lo = min(v for _, v in ds) // 1000 * 1000
    hi = -(-max(v for _, v in ds) // 1000) * 1000
    x = lambda d: L + (W - L - R) * (_ymd(d) - d0).days / span
    y = lambda v: T + (H - T - B) * (hi - v) / max(1, hi - lo)
    pts = " ".join(f"{x(d):.1f},{y(v):.1f}" for d, v in ds)
    grid = "".join(f'<line x1="{L}" y1="{y(v):.1f}" x2="{W - R}" y2="{y(v):.1f}" stroke="currentColor" opacity=".18"/>'
                   f'<text x="{L - 5}" y="{y(v) + 3.5:.1f}" text-anchor="end">₹{pg.inr(v)}</text>'
                   for v in (lo, (lo + hi) // 2, hi))
    label = f"Line chart of the Kerala 22K gold rate per gram from {pg.dlabel(ds[0][0], 'en')} to {pg.dlabel(ds[-1][0], 'en')}"
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{label}" style="display:block;width:100%;max-width:680px;height:auto;font-size:10px;fill:currentColor">{grid}'
            f'<polyline points="{pts}" fill="none" stroke="#b8860b" stroke-width="2" stroke-linejoin="round"/>'
            f'<text x="{L}" y="{H - 7}">{pg.dlabel(ds[0][0], "en")}</text>'
            f'<text x="{W - R}" y="{H - 7}" text-anchor="end">{pg.dlabel(ds[-1][0], "en")}</text></svg>')


def build(base, rate, date, updated, days):
    ds = sorted(days.items())
    first_d, first_v = ds[0]
    hi_d, hi_v = max(ds, key=lambda x: (x[1], x[0]))
    lo_d, lo_v = min(ds, key=lambda x: (x[1], x[0]))
    # biggest one-day moves, only between consecutive calendar days
    moves = []
    for (d0, v0), (d1, v1) in zip(ds, ds[1:]):
        if _ymd(d1) - _ymd(d0) == timedelta(days=1):
            moves.append((v1 - v0, d1))
    up = max(moves) if moves else None
    down = min(moves) if moves else None
    since = pg.dlabel(first_d, "en")
    # month groups
    months = {}
    for d, v in ds:
        months.setdefault(d[:7], []).append((d, v))
    full, single = [], []
    for ym in sorted(months):
        pts = months[ym]
        if len(pts) >= 5:
            vals = [v for _, v in pts]
            full.append((ym, sum(vals) / len(vals), max(vals), min(vals)))
        else:
            single.append((ym, pts))

    def mlabel(ym):
        y, m = ym.split("-")
        return f"{MONTHS_LONG[int(m) - 1][:3]} {y}"

    def table(rows, head, cls="sm"):
        th = "".join(f"<th>{h}</th>" for h in head)
        return f'<div style="overflow-x:auto"><table class="rt {cls}"><tr>{th}</tr>{"".join(rows)}</table></div>'

    rows_full = []
    for i, (ym, avg, hi, lo) in enumerate(reversed(full)):
        idx = len(full) - 1 - i
        mlink = f'<a href="{month_gen.slug(ym)}">{mlabel(ym)}</a>' if ym in month_gen.months(days) else mlabel(ym)
        rows_full.append(f"<tr><td>{mlink}</td><td>₹{pg.inr(avg)}</td><td>₹{pg.inr(avg * 8)}</td>"
                         f"<td>₹{pg.inr(hi * 8)}</td><td>₹{pg.inr(lo * 8)}</td></tr>")
    rows_single = []
    sv = [(ym, pts[0]) for ym, pts in single]
    for i, (ym, (d, v)) in enumerate(reversed(sv)):
        idx = len(sv) - 1 - i
        ch = "–" if idx == 0 else _pct(v, sv[idx - 1][1][1])
        rows_single.append(f"<tr><td>{pg.dlabel(d, 'en')}</td><td>₹{pg.inr(v)}</td><td>₹{pg.inr(v * 8)}</td><td>{ch}</td></tr>")

    full_start = pg.dlabel(months[full[0][0]][0][0], "en") if full else ""
    g_now, p_now = pg.inr(rate), pg.inr(rate * 8)
    title = f"Kerala Gold Rate History Chart since {MONTHS_LONG[int(first_d[5:7]) - 1][:3]} {first_d[:4]}: Gram, Pavan"
    desc = (f"Kerala gold rate history, month by month since {MONTHS_LONG[int(first_d[5:7])-1][:3]} {first_d[:4]}: average, high, low per gram and pavan, "
            f"record ₹{pg.inr(hi_v * 8)} per pavan.")
    h1 = "Kerala Gold Rate History (22K, per gram and per pavan)"
    lead = (f"Kerala 22K gold has gone from \u20b9{pg.inr(first_v)} per gram on {since} to \u20b9{g_now} per gram "
            f"(\u20b9{p_now} per pavan) on {pg.dlabel(date, 'en')}, {'a rise' if rate >= first_v else 'a fall'} of {_pct(rate, first_v).lstrip('+\u2212')}. "
            f"The record high in these records is \u20b9{pg.inr(hi_v)} per gram (\u20b9{pg.inr(hi_v * 8)} per pavan) on {pg.dlabel(hi_d, 'en')}.")

    hl = [
        ("Today", f"{pg.dlabel(date, 'en')}", f"₹{g_now}", f"₹{p_now}"),
        ("Record high", pg.dlabel(hi_d, "en"), f"₹{pg.inr(hi_v)}", f"₹{pg.inr(hi_v * 8)}"),
        ("Lowest saved", pg.dlabel(lo_d, "en"), f"₹{pg.inr(lo_v)}", f"₹{pg.inr(lo_v * 8)}"),
    ]
    hl_rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in hl)
    mv = ""
    if up and down:
        mv = (f"<tr><td>Biggest one-day rise</td><td>{pg.dlabel(up[1], 'en')}</td><td>+₹{pg.inr(up[0])}</td><td>+₹{pg.inr(up[0] * 8)}</td></tr>"
              f"<tr><td>Biggest one-day fall</td><td>{pg.dlabel(down[1], 'en')}</td><td>−₹{pg.inr(abs(down[0]))}</td><td>−₹{pg.inr(abs(down[0]) * 8)}</td></tr>")
    off_peak = _pct(rate, hi_v)

    faqs = [
        ("What was the highest gold rate in Kerala?",
         f"In the rates saved on this site, the highest 22K rate was ₹{pg.inr(hi_v)} per gram (₹{pg.inr(hi_v * 8)} per pavan) on {pg.dlabel(hi_d, 'en')}."),
        ("How does today's rate compare with the peak?",
         f"On {pg.dlabel(date, 'en')} the 22K rate is ₹{g_now} per gram, which is {off_peak} compared with the record high of ₹{pg.inr(hi_v)} per gram."),
        ("How are these monthly numbers worked out?",
         "From December 2025 the site saves the rate every day, so each month shows the average, the highest and the lowest of the saved daily 22K rates. Before that, only the mid-month (15th) rate was saved, so those months show one rate."),
        ("Where does the rate come from?",
         "The 22K rate is the daily board rate of the All Kerala Gold & Silver Merchants Association (AKGSMA) when it is available. Until it is posted, the latest rate from public Kerala gold-rate websites is used."),
    ]
    ld_faq = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
    url = base + SLUG
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": "en-IN",
         "dateModified": updated, "isBasedOn": pg.BASED_ON, "isPartOf": {"@type": "WebSite", "url": base, "name": "Kerala Gold Rate"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Kerala Gold Rate", "item": base},
            {"@type": "ListItem", "position": 2, "name": "Gold rate history", "item": url}]},
        {"@type": "FAQPage", "mainEntity": ld_faq},
        {"@type": "Dataset", "@id": url + "#dataset", "name": "Kerala gold rate per day (22K, 24K, 18K) since " + since,
         "description": "The AKGSMA board gold rate in Kerala for every day saved on keralagoldrates.in: 22K per gram and per pavan (8 g), "
                        "plus 24K and 18K per gram worked out from the 22K rate. Prices in Indian rupees.",
         "url": url, "keywords": ["Kerala gold rate", "gold price history", "22K", "pavan", "AKGSMA"],
         "creator": {"@type": "Organization", "name": "Kerala Gold Rate", "url": base},
         "isBasedOn": pg.BASED_ON, "inLanguage": "en-IN",
         "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
         "spatialCoverage": {"@type": "Place", "name": "Kerala, India"},
         "temporalCoverage": f"{first_d}/{ds[-1][0]}", "dateModified": updated,
         "variableMeasured": ["22K gold price per gram (INR)", "22K gold price per pavan (INR)", "24K gold price per gram (INR)", "18K gold price per gram (INR)"],
         "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": base + CSV}]},
    ]}
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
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
    body = f"""<header class="top"><div class="top-in"><a class="brand" href="./"><img src="logo-mark.svg" width="30" height="30" alt="Kerala Gold Rate logo"><span>Kerala Gold Rate</span></a><nav aria-label="Pages"><a href="./">Home</a><a href="about.html">About</a><a href="contact.html">Contact</a><a href="privacy.html">Privacy</a></nav></div><div class="zari" aria-hidden="true"></div></header>
<main class="page">
<h1>{esc(h1)}</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>Kerala gold rate history: highlights</h2>
{table([hl_rows + mv], ["Record", "Date", "Per gram", "Per pavan"])}

<h2>Kerala gold rate chart (22K per gram)</h2>
{chart(ds)}
<p class="small">Every rate saved on this site, spaced by date. Before {esc(full_start)} only the rate on the 15th of each month was saved.</p>

<h2>Monthly Kerala gold rate since {esc(full_start)}</h2>
{table(rows_full, ["Month", "Avg per gram", "Avg per pavan", "High per pavan", "Low per pavan"], "sm m")}
<p class="small">See also: <a href="highest-gold-rate-kerala.html">Highest gold rate in Kerala</a> · <a href="gold-rate-dubai-vs-kerala.html">Gold rate Dubai vs Kerala</a>.</p>
<p class="small">Averages, highs and lows are worked out from the 22K rate saved each day. One pavan is 8 grams. Open a month for its daily rates.</p>

<h2>Mid-month rates, {esc(mlabel(single[0][0])) if single else ""} to {esc(mlabel(single[-1][0])) if single else ""}</h2>
{table(rows_single, ["Date", "Per gram", "Per pavan", "vs previous"], "sm m")}
<p class="small">For these months only the rate on the 15th was saved, so they show one rate each.</p>

<div class="box"><a class="btn" href="./">See today's gold rate</a><p class="small">Live 22K, 24K and 18K rates, charts, the buying guide and the jewellery price calculator.</p></div>

<h2>Download the Kerala gold rate history (CSV)</h2>
<p>All {len(ds)} saved days as one CSV file: date, 22K per gram, 22K per pavan, and 24K and 18K per gram. It opens in Excel and Google Sheets and updates every day. You can use it free of charge if you credit <a href="https://creativecommons.org/licenses/by/4.0/" rel="license noopener">keralagoldrates.in under CC BY 4.0</a>.</p>
<p><a class="btn" href="{CSV}" download>Download gold-rate-kerala.csv</a></p>
<p class="small">Free to use in articles, videos and reports. Please credit "Kerala Gold Rate" with a link to <a href="{SLUG}">this page</a>. The 22K rate is the AKGSMA board rate; 24K and 18K are worked out from it. Before {mlabel(full[0][0]) if full else ""} only the rate on the 15th of each month was saved.</p>

<h2>Questions about the gold rate history</h2>
<div class="faq">{faq_html}</div>

{pg.districts_grid("en")}
<p class="small">Rates are indicative: your jeweller's final price can differ, and making charges, GST and hallmarking are extra. Sources: <a href="about.html#sources">how the rates are collected</a>.</p>
</main>
<footer><div class="foot-in"><p>Kerala Gold Rate is an independent, free site with no ads. Not financial advice. <a href="about.html">About</a> · <a href="contact.html">Contact</a> · <a href="privacy.html">Privacy</a> · <a href="widget.html">Website widget</a> · <a href="https://www.instagram.com/keralagoldrates.in/" rel="me noopener" target="_blank">Instagram</a></p></div></footer>"""
    return '<!doctype html>\n<html lang="en-IN">\n<head>\n' + "\n".join(head) + f"\n</head>\n<body>\n{body}\n</body>\n</html>\n"
