"""Two search-landing pages built from real saved data:
highest-gold-rate-kerala.html (record highs from data.json) and gold-rate-dubai-vs-kerala.html (Gulf shop rates and USD/INR from global.json)."""
import html
import customs_calc
import json

import month_gen as mg
import pages_gen as pg

HIGH_SLUG = "highest-gold-rate-kerala.html"
DUBAI_SLUG = "gold-rate-dubai-vs-kerala.html"
GULF = [("AE", "UAE (Dubai)", "AED", 3.6725, 2), ("SA", "Saudi Arabia", "SAR", 3.75, 2), ("QA", "Qatar", "QAR", 3.64, 2),
        ("KW", "Kuwait", "KWD", 0.307, 3), ("OM", "Oman", "OMR", 0.3845, 3), ("BH", "Bahrain", "BHD", 0.376, 3)]


def esc(s):
    return html.escape(s, quote=True)


def _pct(a, b):
    return f"{(a - b) / b * 100:+.1f}%".replace("-", "−")


def _page(base, slug, title, desc, updated, nodes, crumb, main, alt=None):
    url = base + slug
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": "en-IN",
         "dateModified": updated, "isBasedOn": pg.BASED_ON, "isPartOf": {"@type": "WebSite", "url": base, "name": "Kerala Gold Rate"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Kerala Gold Rate", "item": base},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]},
    ] + nodes}
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    head = [
        '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{esc(title)}</title>", f'<meta name="description" content="{esc(desc)}">', f'<link rel="canonical" href="{url}">',
        *([f'<link rel="alternate" hreflang="en-IN" href="{url}">', f'<link rel="alternate" hreflang="ml-IN" href="{alt}">',
           f'<link rel="alternate" hreflang="x-default" href="{url}">'] if alt else []),
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">', '<meta name="theme-color" content="#0E3B2E">',
        '<meta property="og:type" content="website">', '<meta property="og:site_name" content="Kerala Gold Rate">',
        f'<meta property="og:title" content="{esc(title)}">', f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{base}og-image.png">',
        '<meta property="og:locale" content="en_IN">', f'<meta property="og:updated_time" content="{esc(updated)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">', '<link rel="apple-touch-icon" href="apple-touch-icon.png">',
        '<link rel="stylesheet" href="pages.css">', '<script src="bg.js" defer></script>', f'<script type="application/ld+json">{ld_json}</script>']
    return ('<!doctype html>\n<html lang="en-IN">\n<head>\n' + "\n".join(head) +
            f"\n</head>\n<body>\n{mg.HEADER}\n<main class=\"page\">\n{main}\n</main>\n{mg.FOOTER}\n</body>\n</html>\n")


def _faq(faqs):
    node = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    return node, "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)


def _table(rows, head, cls="sm"):
    th = "".join(f"<th>{h}</th>" for h in head)
    return f'<div style="overflow-x:auto"><table class="rt {cls}"><tr>{th}</tr>{"".join(rows)}</table></div>'


def highest(base, rate, date, updated, days):
    ds = sorted(days.items())
    if len(ds) < 30:
        return None
    hi_d, hi_v = max(ds, key=lambda x: (x[1], x[0]))
    lo_d, lo_v = min(ds, key=lambda x: (x[1], x[0]))
    top = sorted(ds, key=lambda x: (-x[1], x[0]))[:10]
    off = _pct(rate, hi_v)
    below = rate < hi_v
    first_d = ds[0][0]
    title = "Highest Gold Rate in Kerala: Record High per Gram and Pavan"
    desc = (f"Highest gold rate in Kerala: record 22K ₹{pg.inr(hi_v)}/g (₹{pg.inr(hi_v * 8)} per pavan) on {pg.dlabel(hi_d, 'en')}. "
            f"Top 10 days and monthly highs.")
    lead = (f"The highest 22K gold rate in Kerala in our records is ₹{pg.inr(hi_v)} per gram, or ₹{pg.inr(hi_v * 8)} per pavan, on {pg.dlabel(hi_d, 'en')}. "
            f"Today ({pg.dlabel(date, 'en')}) the rate is ₹{pg.inr(rate)} per gram, which is {off.lstrip('+−')} {'below' if below else 'above'} that peak.")
    rows_top = "".join(f"<tr><td>{i + 1}</td><td>{pg.dlabel(d, 'en')}</td><td>₹{pg.inr(v)}</td><td>₹{pg.inr(v * 8)}</td></tr>" for i, (d, v) in enumerate(top))
    ms = mg.months(days)
    rows_m = []
    for ym in reversed(ms):
        pts = [(d, v) for d, v in ds if d[:7] == ym]
        h = max(pts, key=lambda x: (x[1], x[0]))
        l = min(pts, key=lambda x: (x[1], x[0]))
        rows_m.append(f'<tr><td><a href="{mg.slug(ym)}">{esc(mg.name(ym))}</a></td><td>₹{pg.inr(h[1] * 8)}</td><td>{pg.dlabel(h[0], "en")}</td>'
                      f"<td>₹{pg.inr(l[1] * 8)}</td></tr>")
    faqs = [
        ("What is the highest gold rate in Kerala?",
         f"In the rates saved on this site, the highest 22K rate was ₹{pg.inr(hi_v)} per gram (₹{pg.inr(hi_v * 8)} per pavan) on {pg.dlabel(hi_d, 'en')}."),
        ("Is gold in Kerala below its record today?" if below else "Is gold in Kerala at a record today?",
         f"On {pg.dlabel(date, 'en')} the 22K rate is ₹{pg.inr(rate)} per gram, which is {off.lstrip('+−')} {'below' if below else 'above'} the record of ₹{pg.inr(hi_v)} per gram."),
        ("What was the lowest gold rate in these records?",
         f"₹{pg.inr(lo_v)} per gram (₹{pg.inr(lo_v * 8)} per pavan) on {pg.dlabel(lo_d, 'en')}."),
        ("How complete are these records?",
         "The site saves the AKGSMA board rate every day from December 2025. Before that only the rate on the 15th of each month was saved, so a short-lived peak before December 2025 could be missing."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › Highest gold rate in Kerala</p>
<h1>Highest Gold Rate in Kerala (22K)</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>Top 10 highest gold rate days in Kerala</h2>
{_table([rows_top], ["#", "Date", "Per gram", "Per pavan"])}
<p class="small">22K gold, AKGSMA board rate, one pavan is 8 grams. Records start {esc(pg.dlabel(first_d, 'en'))}; daily from December 2025.</p>

<h2>Highest and lowest gold rate in Kerala each month</h2>
{_table(rows_m, ["Month", "High per pavan", "On", "Low per pavan"], "sm m")}

<div class="box"><a class="btn" href="./">See today's gold rate</a><p class="small">Live 22K, 24K and 18K rates, charts and the jewellery price calculator.</p></div>

<h2>Questions about record gold rates</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="gold-rate-history.html">Kerala gold rate history</a> · <a href="{DUBAI_SLUG}">Gold rate Dubai vs Kerala</a>. Rates are indicative; your jeweller's final price can differ.</p>"""
    return _page(base, HIGH_SLUG, title, desc, updated, [node], "Highest gold rate in Kerala", main)


def dubai(base, rate, date, updated, g):
    gulf = (g or {}).get("gulf") or {}
    r = gulf.get("r") or {}
    fx = ((g or {}).get("usdinr") or {})
    if not r.get("AE") or not fx:
        return None
    fk = sorted(fx)[-1]
    usd = float(fx[fk])
    gdate = gulf.get("date", "")
    rows, ae = [], None
    for code, name, cur, peg, dec in GULF:
        p = r.get(code)
        if not p:
            continue
        loc = p.get("22") or (p.get("24") or 0) * 22 / 24
        if not loc:
            continue
        inr_g = loc * usd / peg
        diff = rate - inr_g
        nd = lambda v: f"{v:,.{dec}f}"
        rows.append(f"<tr><td>{name}</td><td>{cur} {nd(loc)}</td><td>₹{pg.inr(inr_g)}</td><td>₹{pg.inr(inr_g * 8)}</td>"
                    f"<td>₹{pg.inr(abs(diff) * 8)} {'cheaper' if diff >= 0 else 'costlier'}</td></tr>")
        if code == "AE":
            ae = (loc, inr_g, diff)
    if not ae:
        return None
    loc, inr_g, diff = ae
    cheaper = diff >= 0
    pct = abs(diff) / rate * 100
    gd = pg.dlabel(gdate, "en") if gdate else "the latest update"
    title = "Gold Rate Dubai vs Kerala Today: UAE Price in Rupees"
    desc = (f"Dubai 22K gold today: AED {loc:,.2f} per gram = ₹{pg.inr(inr_g * 8)} per pavan, against ₹{pg.inr(rate * 8)} in Kerala. "
            f"Saudi, Qatar, Kuwait, Oman and Bahrain compared.")
    lead = (f"On {gd}, 22K gold in the UAE costs AED {loc:,.2f} per gram, which is about ₹{pg.inr(inr_g)} per gram or ₹{pg.inr(inr_g * 8)} per pavan "
            f"at ₹{usd:.2f} to the US dollar. Kerala's rate on {pg.dlabel(date, 'en')} is ₹{pg.inr(rate)} per gram (₹{pg.inr(rate * 8)} per pavan), "
            f"so the gold itself is {'cheaper' if cheaper else 'costlier'} in the UAE by about ₹{pg.inr(abs(diff) * 8)} per pavan ({pct:.1f}%).")
    faqs = [
        ("Is gold cheaper in Dubai than in Kerala?",
         f"On {gd} the UAE 22K shop rate converts to about ₹{pg.inr(inr_g * 8)} per pavan, against ₹{pg.inr(rate * 8)} in Kerala, "
         f"so it is {'cheaper' if cheaper else 'costlier'} by about ₹{pg.inr(abs(diff) * 8)} per pavan. This compares the gold itself; making charges, VAT, GST and customs rules are extra."),
        ("Why can gold be cheaper in the UAE?",
         "Kerala's price reflects India's import duty on gold, which Gulf shop rates do not include, and the exchange rate also moves the comparison. Making charges and taxes differ in each country."),
        ("Can I bring gold from Dubai to Kerala?",
         "Indian customs allow only a limited amount of gold to be brought in without duty, and the rules and limits change. Check the current customs rules before you buy."),
        ("Where do these Gulf prices come from?",
         f"They are shop rates published for each country ({gulf.get('src', 'a public gold-rate site')}, {gd}), converted to rupees at the US dollar rate of {pg.dlabel(fk, 'en')} (₹{usd:.2f}) from the European Central Bank."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › Gold rate Dubai vs Kerala</p>
<h1>Gold Rate Dubai vs Kerala Today</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>22K gold in the Gulf, in rupees</h2>
{_table(rows, ["Country", "Per gram (local)", "Per gram (₹)", "Per pavan (₹)", "Against Kerala (per pavan)"], "sm m")}
<p class="small">Gulf shop rates for 22K gold ({esc(gd)}), converted at ₹{usd:.2f} per US dollar. Making charges, VAT and taxes are not included. Kerala: ₹{pg.inr(rate)} per gram, ₹{pg.inr(rate * 8)} per pavan.</p>

<div class="box"><a class="btn" href="./#s-gulf">Compare other karats and weights</a><p class="small">The home page compares 18K to 24K and any weight with the Gulf price.</p></div>

{customs_calc.build("en", rate)}

<h2>Questions about Dubai and Kerala gold prices</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="gold-rate-history.html">Kerala gold rate history</a> · <a href="{HIGH_SLUG}">Highest gold rate in Kerala</a> · <a href="gulf-gold-rate-today.html">Gulf gold rate today (UAE, Saudi, Qatar, Kuwait)</a> · <a href="uae-gold-rate-today.html">UAE gold rate today</a> · <a href="saudi-gold-rate-today.html">Saudi</a> · <a href="qatar-gold-rate-today.html">Qatar</a> · <a href="kuwait-gold-rate-today.html">Kuwait</a>. Rates are indicative.</p>"""
    return _page(base, DUBAI_SLUG, title, desc, updated, [node], "Gold rate Dubai vs Kerala", main)


def all_pages(base, rate, date, updated, days, g):
    out = {}
    for slug, page in ((HIGH_SLUG, highest(base, rate, date, updated, days)), (DUBAI_SLUG, dubai(base, rate, date, updated, g))):
        if page:
            out[slug] = page
    return out
