"""Two search-landing pages built from real saved data:
highest-gold-rate-kerala.html (record highs from data.json) and gold-rate-dubai-vs-kerala.html (Gulf shop rates and USD/INR from global.json)."""
import datetime as dt
import html
import os
import ratecalc as rc
import customs_calc
import json

import month_gen as mg
import pages_gen as pg

HIGH_SLUG = "highest-gold-rate-kerala.html"
DUBAI_SLUG = "gold-rate-dubai-vs-kerala.html"
METHOD_SLUG = "gold-rate-methodology.html"
GULF = [("AE", "UAE (Dubai)", "AED", 3.6725, 2), ("SA", "Saudi Arabia", "SAR", 3.75, 2), ("QA", "Qatar", "QAR", 3.64, 2),
        ("KW", "Kuwait", "KWD", 0.307, 3), ("OM", "Oman", "OMR", 0.3845, 3), ("BH", "Bahrain", "BHD", 0.376, 3)]


def esc(s):
    return html.escape(s, quote=True)


def _pct(a, b):
    return f"{(a - b) / b * 100:+.1f}%".replace("-", "−")


def _page(base, slug, title, desc, updated, nodes, crumb, main, alt=None, image=None):
    img_url, img_alt = image or ("og-image.png", "Kerala Gold Rate: today's 22K gold price")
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
        f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{base}{img_url}">', f'<meta property="og:image:alt" content="{esc(img_alt)}">',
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


def dubai(base, rate, date, updated, g, days=None):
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
    title = "Dubai vs Kerala Gold Rate Today: Cheaper After Duty?"
    desc = (f"Dubai 22K gold today is ₹{pg.inr(inr_g * 8)} per pavan against ₹{pg.inr(rate * 8)} in Kerala. "
            f"See the exchange rate used, free allowance and a customs duty calculator.")
    lead = (f"On {gd}, 22K gold in the UAE costs AED {loc:,.2f} per gram, which is about ₹{pg.inr(inr_g)} per gram or ₹{pg.inr(inr_g * 8)} per pavan "
            f"at ₹{usd:.2f} to the US dollar. Kerala's rate on {pg.dlabel(date, 'en')} is ₹{pg.inr(rate)} per gram (₹{pg.inr(rate * 8)} per pavan), "
            f"so the gold itself is {'cheaper' if cheaper else 'costlier'} in the UAE by about ₹{pg.inr(abs(diff) * 8)} per pavan ({pct:.1f}%).")
    gap_g = diff                      # rupees per gram, Kerala minus UAE
    be = gap_g / inr_g * 100          # break-even duty, % of the UAE price
    peg_ae = GULF[0][3]
    # Kerala rate today against last month, from the saved daily rates
    ds_ = sorted((days or {}).items())
    cmp_rows = ""
    if ds_:
        import datetime as _dt
        t_d = _dt.date.fromisoformat(date)
        pm_end = t_d.replace(day=1) - _dt.timedelta(days=1)
        pm_key = pm_end.strftime("%Y-%m")
        pm = [v for d_, v in ds_ if d_.startswith(pm_key)]
        m_ago = (t_d.replace(day=1) - _dt.timedelta(days=1)).replace(day=min(t_d.day, pm_end.day)).isoformat()
        past = [(d_, v) for d_, v in ds_ if d_ <= m_ago]
        if pm and past:
            pd_, pv_ = past[-1]
            avg_pm = sum(pm) / len(pm)
            ch1 = (rate - pv_) / pv_ * 100
            ch2 = (rate - avg_pm) / avg_pm * 100
            sg = lambda x: ("+" if x >= 0 else "−") + f"{abs(x):.1f}%"
            cmp_rows = (f"<tr><td>Today ({esc(pg.dlabel(date, 'en'))})</td><td>₹{pg.inr(rate)}</td><td>₹{pg.inr(rate * 8)}</td><td>–</td></tr>"
                        f"<tr><td>A month ago ({esc(pg.dlabel(pd_, 'en'))})</td><td>₹{pg.inr(pv_)}</td><td>₹{pg.inr(pv_ * 8)}</td><td>{sg(ch1)}</td></tr>"
                        f"<tr><td>Average of {esc(pm_end.strftime('%B %Y'))}</td><td>₹{pg.inr(avg_pm)}</td><td>₹{pg.inr(avg_pm * 8)}</td><td>{sg(ch2)}</td></tr>")
    if cheaper:
        save20, save40 = gap_g * 20, gap_g * 40
        allow_txt = (f"At today's gap of ₹{pg.inr(gap_g)} per gram on the gold alone, 20 g saves about ₹{pg.inr(save20)} and 40 g about ₹{pg.inr(save40)} "
                     f"if the whole quantity falls inside your free allowance. Making charges and shop prices in the Gulf change this, so use a real quote.")
        be_txt = (f"Today the UAE rate is {be:.1f}% below Kerala's after conversion, so for gold above the free allowance the duty rate would have to be lower than "
                  f"about {be:.1f}% of the UAE price for the purchase to save money on the gold alone.")
    else:
        allow_txt = "Today the UAE rate is not below Kerala's after conversion, so there is no saving on the gold itself, even inside the free allowance."
        be_txt = "Because the UAE rate is not below Kerala's today, duty on any extra gold would only add to the cost."
    CBIC = "https://www.cbic.gov.in/resources/htdocs-cbec/"
    faqs = [
        ("How can I tell if buying gold in Dubai will save money after customs duty?",
         f"Convert the Gulf price to rupees, add the jeweller's making charge and any local VAT, add customs duty on the weight above your free allowance, then compare the total with the Kerala price plus making charge and 3% GST. {be_txt}"),
        ("How much customs duty is charged on gold brought from Dubai?",
         "That depends on who you are and how much you bring. CBIC's traveller guide says a resident or tourist of Indian origin who has stayed abroad for more than one year may bring jewellery duty-free up to 40 grams (female) or 20 grams (others). "
         "Gold above that can be brought under Notification 45/2025-Customs if you have stayed abroad at least six months, pay in convertible foreign currency and bring no more than 1 kg. "
         "We could not confirm today's duty percentage from an official page: CBIC's passenger guide still shows 6% (5% basic duty plus 1% AIDC), and news reports say the gold duty rose to 15% from 13 May 2026. Confirm with customs before you travel."),
        ("Which tools compare gold prices abroad and at home with customs duty?",
         "This page does it: it converts the Gulf shop rate to rupees, compares it with the Kerala board rate per pavan, and has a customs duty calculator where you choose the duty rate. "
         "Most price comparison tools stop at the exchange-rate step and leave out duty and making charges, so check what a tool includes before you rely on it."),
        ("How do gold price comparison tools handle exchange rates?",
         f"They convert the local price into rupees. Here, each Gulf rate is divided by the fixed rate its currency is tied to against the US dollar (for the UAE dirham, {peg_ae} per dollar) and multiplied by the rupee-dollar rate "
         f"of ₹{usd:.2f} from the European Central Bank dated {pg.dlabel(fk, 'en')}. A comparison is only as fresh as that rate, and your bank or card will use its own rate."),
        ("How can I check whether today's gold rate in Kerala is higher than last month?",
         "Compare today's 22K rate with the same date last month and with last month's average. The table on this page does that with the saved daily AKGSMA rates, and the rate history page lists every day."),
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
{pg.stamp_gulf_html(updated, "en", gdate, gulf.get("src", ""), fk, usd)}

<h2>22K gold in the Gulf, in rupees</h2>
{_table(rows, ["Country", "Per gram (local)", "Per gram (₹)", "Per pavan (₹)", "Against Kerala (per pavan)"], "sm m")}
<p class="small">Gulf shop rates for 22K gold ({esc(gd)}), converted at ₹{usd:.2f} per US dollar. Making charges, VAT and taxes are not included. Kerala: ₹{pg.inr(rate)} per gram, ₹{pg.inr(rate * 8)} per pavan.</p>

<div class="box"><a class="btn" href="./#s-gulf">Compare other karats and weights</a><p class="small">The home page compares 18K to 24K and any weight with the Gulf price.</p></div>

<h2>Does buying gold in Dubai save money after customs duty?</h2>
<p>{esc(allow_txt)}</p>
<p>{esc(be_txt)}</p>
<ol class="list">
<li><strong>Convert the Gulf price.</strong> Take the price per gram in dirhams (or the local currency) and convert it to rupees, as the table above does.</li>
<li><strong>Add the jeweller's charges.</strong> Add the making charge, and any VAT or other local tax you will not get back.</li>
<li><strong>Check your allowance.</strong> Free jewellery allowance is by weight and depends on how long you have lived abroad (see below). Only the part above it is charged duty.</li>
<li><strong>Add duty on the excess.</strong> Use the calculator below with the rate you confirm with customs.</li>
<li><strong>Compare with Kerala.</strong> Take the Kerala rate per gram, add the same making charge and 3% GST, and compare the two totals.</li>
</ol>

<h2>How exchange rates are handled on this page</h2>
<p>Gulf shop rates are in local currency. Each one is divided by the rate its currency is tied to against the US dollar (UAE dirham: {peg_ae} per dollar, Saudi riyal: 3.75, Qatari riyal: 3.64) and then multiplied by the rupee-dollar rate of ₹{usd:.2f} from the European Central Bank, dated {esc(pg.dlabel(fk, 'en'))}. Kuwaiti dinar, Omani rial and Bahraini dinar use the rates in the table above. The money-changer or bank rate you actually get will differ, and so will the Gulf shop price if you bargain.</p>

<h2>What customs publishes about gold in baggage</h2>
<ul class="list">
<li><strong>Jewellery allowance.</strong> A resident or tourist of Indian origin who has stayed abroad for more than one year may bring jewellery duty-free up to 40 grams (female) or 20 grams (other than female). Source: <a href="{CBIC}travellerguide_atithi.pdf" rel="noopener" target="_blank">CBIC traveller guide</a>.</li>
<li><strong>Gold beyond that.</strong> An eligible passenger of Indian origin or holding a valid Indian passport may bring gold and ornaments under Notification 45/2025-Customs (24 October 2025) if returning after at least six months abroad, with duty paid in convertible foreign currency and no more than 1 kg per passenger. The weight-based allowance does not apply to bullion. Source: <a href="{CBIC}frequently_asked_questions_faqs.pdf" rel="noopener" target="_blank">CBIC passenger FAQs</a>.</li>
<li><strong>Value used for duty.</strong> CBIC says duty value of gold is the tariff value published in its notifications, not necessarily the price on your receipt. Source: <a href="{CBIC}Customs_Clearance_of_Passengers_at_a_Glance_2.pdf" rel="noopener" target="_blank">Customs Clearance of Passengers at a Glance</a>.</li>
<li><strong>Duty rate.</strong> The same guide lists 6% (5% basic duty plus 1% AIDC) for up to 1 kg, but news reports say the gold duty rose to 15% from 13 May 2026, and we could not find the baggage rate on an official page that reflects it. Ask customs, or check cbic.gov.in, before you rely on a figure.</li>
</ul>

<h2>Is today's Kerala gold rate higher than last month?</h2>
{_table([cmp_rows], ["Day", "22K per gram", "22K per pavan", "Today against it"], "sm m") if cmp_rows else ""}
<p class="small">From the daily 22K AKGSMA board rates saved on this site. <a href="gold-rate-history.html">Full rate history</a> · <a href="{HIGH_SLUG}">Highest rates in Kerala</a>.</p>

{customs_calc.build("en", rate)}

<h2>Questions about Dubai and Kerala gold prices</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="gold-rate-history.html">Kerala gold rate history</a> · <a href="{HIGH_SLUG}">Highest gold rate in Kerala</a> · <a href="gulf-gold-rate-today.html">Gulf gold rate today (UAE, Saudi, Qatar, Kuwait)</a> · <a href="uae-gold-rate-today.html">UAE gold rate today</a> · <a href="saudi-gold-rate-today.html">Saudi</a> · <a href="qatar-gold-rate-today.html">Qatar</a> · <a href="kuwait-gold-rate-today.html">Kuwait</a>. Rates are indicative.</p>"""
    return _page(base, DUBAI_SLUG, title, desc, updated, [node], "Gold rate Dubai vs Kerala", main)


def methodology(base, rate, date, updated):
    title = "How We Calculate Kerala Gold Rates: Method and Terms"
    desc = "Where each rate comes from, how 22K, 24K, 18K and pavan values are worked out, what the dates mean, how to report a mistake, and terms of use."
    g22, g24, g18 = rate, rc.gram(rate, 24), rc.gram(rate, 18)
    main = f"""<nav class="crumb" aria-label="Breadcrumb"><a href="./">Kerala Gold Rate</a> › How we calculate</nav>
<h1>How we calculate Kerala gold rates</h1>
<p class="lead">This page explains, in plain steps, where each number on the site comes from, how the 24K, 18K and pavan figures are worked out, what the dates on a page mean, and what to do if you find a mistake. For the full list of sources see <a href="about.html#sources">About</a>.</p>

<h2>1. One source rate: the 22K board rate</h2>
<p>The Kerala 22K rate per gram is the daily board rate announced by the All Kerala Gold &amp; Silver Merchants Association (AKGSMA; see <a href="akgsma-gold-rate-today.html">AKGSMA gold rate today</a>). When the AKGSMA page shows today's date, we use it and mark the rate as verified. Until then we show the latest rate reported by public Kerala gold-rate websites, and replace it when AKGSMA posts. 24K and other karats are worked out from this number. For 18K, today’s figure is the board’s own 18K rate when the page has been read; past days are worked out from 22K. All pages use the same figures.</p>

<h2>2. Karats, grams and pavan</h2>
<ol class="list">
<li><strong>Per-gram rate for any karat</strong> = 22K rate × karat ÷ 22, rounded once to the nearest whole rupee (halves round up).</li>
<li><strong>1 pavan</strong> (also called a sovereign) is 8 grams. The pavan rate is the displayed per-gram rate × 8.</li>
<li><strong>Any other weight</strong> is the displayed per-gram rate × the grams.</li>
</ol>
<p>Rounding happens only in step 1, so a per-pavan figure always equals its per-gram figure × 8, on every page. Today's example (22K board rate ₹{pg.inr(g22)} per gram on {esc(pg.dlabel(date, 'en'))}):</p>
{_table([f"<tr><td>22K</td><td>₹{pg.inr(g22)}</td><td>₹{pg.inr(g22 * 8)}</td></tr>", f"<tr><td>24K</td><td>₹{pg.inr(g24)}</td><td>₹{pg.inr(g24 * 8)}</td></tr>", f"<tr><td>18K</td><td>₹{pg.inr(g18)}</td><td>₹{pg.inr(g18 * 8)}</td></tr>"], ["Karat", "Per gram", "1 pavan (8 g)"])}

<h2>3. Jewellery price estimates</h2>
<p>Calculators and bill examples add a making charge you choose and 3% GST on the total of gold value and making charge. The making charge is set by each jeweller, so the result is an estimate. Hallmarking and other shop charges are extra.</p>

<h2>4. Averages, highs and lows</h2>
<p>History pages use one saved 22K board rate for each day. A month's average is the mean of those daily rates; the per-pavan average is the per-gram average, rounded to whole rupees, times 8. The current month is labelled "so far" and a partly finished week shows the days saved, not the full week. High and low are the highest and lowest saved daily rates; on a tie the later date is shown for the high and the earlier date for the low.</p>

<h2>5. What the dates mean</h2>
<p>A page that combines sources shows each source's own date: the Kerala rate with its time (India time), the Gulf shop rate with its date, and the exchange rate with the date of the European Central Bank reference rate, which is published once per working day. These are not the same moment, so a comparison is only as current as its oldest input. The "updated" time on a page is the time of the rate it shows, not the time the page was rebuilt.</p>

<h2>6. Corrections policy</h2>
<ul class="list">
<li>If a rate or figure looks wrong, tell us through the <a href="contact.html">Contact</a> page. Please give the page address, the figure you saw and what you expected.</li>
<li>We check the figure against the source and the saved history. A wrong figure is corrected on the page, and the history is fixed if the saved value was wrong.</li>
<li>Rates are collected by a program, not typed by hand. The code is public in the <a href="https://github.com/emailtosubinkannan-hue/Kerala-Gold-Rate">project repository</a>, so changes can be checked.</li>
<li>Articles are written by the Kerala Gold Rates Research Team. Outside facts are checked against the source named in the article before they are published.</li>
</ul>

<h2>7. Terms of use</h2>
<ul class="list">
<li>The information is for general reference. It is not investment, tax or legal advice, and gold prices can fall as well as rise.</li>
<li>Rates are indicative. Your jeweller's final price, making charges, GST and hallmarking can differ. Confirm the rate with your jeweller before you pay.</li>
<li>Rates come from third-party sources that can be late or wrong. We do not promise that the site is always available or error-free, and we are not responsible for decisions made using it.</li>
<li>Customs rules and duty rates change. Check with Indian customs (cbic.gov.in) before you buy gold abroad.</li>
<li>We do not sell gold or jewellery, and we do not take payments on this site. Headlines and links to other sites belong to their publishers.</li>
<li>You may link to any page of this site. Please do not copy whole pages. For how information about visitors is handled, see <a href="privacy.html">Privacy</a>.</li>
</ul>"""
    node = {"@type": "WebPage", "@id": base + METHOD_SLUG + "#about", "name": title, "url": base + METHOD_SLUG}
    return _page(base, METHOD_SLUG, title, desc, updated, [], "How we calculate", main)


AKGSMA_SLUG = "akgsma-gold-rate-today.html"
DATA = {}


def akgsma(base, rate, date, updated, days):
    """Dedicated page for the 'AKGSMA gold rate today' search: today's board rate, how it is checked, and the day-by-day record."""
    slots = DATA.get("slots", {}) or {}
    today = DATA.get("today", {}) or {}
    verified = bool(today.get("v")) and today.get("date") == date
    ds = sorted(slots)[-10:][::-1]
    if len(ds) < 5:
        return None
    all30 = sorted(slots)[-30:]
    moved = sum(1 for d in all30 if len({v for k, v in slots[d].items() if k in ("m", "a", "e")}) > 1)
    g8, g10 = rate * 8, rate * 10
    title = f"AKGSMA Gold Rate Today: Kerala 22K ₹{pg.inr(rate)}/g, Pavan ₹{pg.inr(g8)}"
    desc = (f"AKGSMA gold rate today ({pg.dlabel(date, 'en')}): 22K ₹{pg.inr(rate)} per gram, ₹{pg.inr(g8)} per pavan. "
            "How the board rate is checked and the last 10 days, check by check.")
    status = ("This is today's AKGSMA board rate, read from the AKGSMA rate page." if verified else
              "AKGSMA had not posted a board rate for today when we last checked, so the rate shown is the latest from public Kerala gold-rate websites. It switches to the AKGSMA board rate once AKGSMA posts it.")
    lead = (f"The AKGSMA 22K gold rate in Kerala for {pg.dlabel(date, 'en')} is ₹{pg.inr(rate)} per gram, which is ₹{pg.inr(g8)} for one pavan (8 g) "
            f"and ₹{pg.inr(g10)} for 10 g. {status}")
    rows = []
    for d in ds:
        sl = slots[d]
        cell = lambda k: f"₹{pg.inr(sl[k])}" if sl.get(k) else "–"
        last = sl.get("e") or sl.get("a") or sl.get("m")
        rows.append(f"<tr><td>{pg.dlabel(d, 'en')}</td><td>{cell('m')}</td><td>{cell('a')}</td><td>{cell('e')}</td><td>₹{pg.inr(last * 8)}</td></tr>")
    faqs = [
        ("What is the AKGSMA gold rate?",
         "AKGSMA is the All Kerala Gold & Silver Merchants Association. It publishes a daily board rate for 22 carat gold per gram and per pavan, "
         "which many Kerala jewellers use as their reference. This site is independent and not connected to AKGSMA."),
        ("What is the AKGSMA gold rate today?",
         f"On {pg.dlabel(date, 'en')} the 22K rate is ₹{pg.inr(rate)} per gram and ₹{pg.inr(g8)} per pavan. " + status),
        ("Is the AKGSMA rate the same in Kochi, Kozhikode and Thiruvananthapuram?",
         "AKGSMA announces one rate for the state, so the district pages on this site show the same board rate. Your jeweller's own counter rate, making charge and GST can still differ."),
        ("Can the AKGSMA rate change during the day?",
         f"Yes. In the last {len(all30)} days we saved, the rate changed within the day on {moved}. The table above shows each check, so you can see the moves."),
        ("What if AKGSMA has not posted today's rate yet?",
         "Until AKGSMA posts its board rate for the day, this site shows the latest rate from public Kerala gold-rate websites and says so. When the AKGSMA rate appears it replaces that figure, and the day's history is updated."),
        ("Does AKGSMA publish a 24K rate?",
         "The board rate we track is the 22K (916) rate. Today’s 18K value is the board’s own figure when available. 24K values and past 18K values are worked out from 22K, so they are estimates."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › AKGSMA gold rate today</p>
<h1>AKGSMA Gold Rate Today (Kerala)</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>Today's AKGSMA board rate (22K)</h2>
{_table([f"<tr><td>1 gram</td><td>₹{pg.inr(rate)}</td></tr>", f"<tr><td>1 pavan (8 g)</td><td>₹{pg.inr(g8)}</td></tr>", f"<tr><td>10 grams</td><td>₹{pg.inr(g10)}</td></tr>"], ["Weight", "22K rate"])}
<p class="small">Per-gram rate rounded to the whole rupee; pavan and 10 g are the per-gram rate times 8 and 10. 24K is worked out from 22K; today’s 18K is the AKGSMA figure when available, see <a href="{METHOD_SLUG}">how we calculate</a>.</p>

<h2>AKGSMA gold rate, last 10 days</h2>
{_table(rows, ["Date", "Before noon", "12 to 5 pm", "After 5 pm", "Pavan at last check"], "sm m")}
<p class="small">22K per gram at each of our checks (India time). A dash means no check was saved in that period. These are our check times, not AKGSMA announcement times.</p>

<h2>How to use the AKGSMA rate for a jewellery bill</h2>
<p>Gold value is the rate times the weight. Add the making charge your jeweller quotes, then 3% GST on the total. For one pavan today at a 10% making charge: gold ₹{pg.inr(g8)}, making ₹{pg.inr(round(g8 * 0.10))}, GST ₹{pg.inr(round((g8 + round(g8 * 0.10)) * 0.03))}, total about ₹{pg.inr(g8 + round(g8 * 0.10) + round((g8 + round(g8 * 0.10)) * 0.03))}. Use the <a href="./#s-calc">jewellery price calculator</a> for other weights and charges.</p>

<div class="box"><a class="btn" href="./">See today's full gold rate</a><p class="small">22K, 24K and 18K rates, charts and the calculator.</p></div>

<h2>Questions about the AKGSMA gold rate</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="gold-rate-1-pavan-kerala.html">1 pavan gold rate</a> · <a href="gold-rate-history.html">Kerala gold rate history</a> · <a href="highest-gold-rate-kerala.html">Highest gold rate in Kerala</a> · <a href="{METHOD_SLUG}">How we calculate</a>. Rates are indicative; your jeweller's final price can differ.</p>"""
    return _page(base, AKGSMA_SLUG, title, desc, updated, [node], "AKGSMA gold rate today", main)


YESTERDAY_SLUG = "gold-rate-yesterday-kerala.html"


def yesterday(base, rate, date, updated, days):
    """'Gold rate yesterday' page: yesterday's saved 22K rate, change against the day before and against today, last 10 days, 30-day range."""
    import datetime as _dt
    keys = sorted(k for k in days if k < date)
    if len(keys) < 5:
        return None
    prev = keys[-1]
    prev2 = keys[-2]
    cal_yday = (_dt.date.fromisoformat(date) - _dt.timedelta(days=1)).isoformat()
    exact = prev == cal_yday
    y, y2 = days[prev], days[prev2]
    y8, t8 = y * 8, rate * 8
    dl = lambda d: pg.dlabel(d, "en")
    word = "yesterday" if exact else "the last saved day before today"
    chg = y - y2
    mv = "rose" if chg > 0 else ("fell" if chg < 0 else "did not change")
    title = f"Gold Rate Yesterday in Kerala: 22K ₹{pg.inr(y)}/g, Pavan ₹{pg.inr(y8)}"
    desc = (f"Gold rate in Kerala yesterday ({dl(prev)}): 22 carat ₹{pg.inr(y)} per gram, ₹{pg.inr(y8)} per pavan. "
            f"Change against the day before, against today, and the last 10 days.")
    mvtxt = (f"The rate {mv}" + ("" if chg == 0 else f" by ₹{pg.inr(abs(chg))} per gram (₹{pg.inr(abs(chg) * 8)} per pavan)") + f" from {dl(prev2)}.")
    tdiff = rate - y
    tcmp = ("Today's rate is the same as " + word + "." if tdiff == 0 else
            f"Today's rate is ₹{pg.inr(abs(tdiff))} per gram {'higher' if tdiff > 0 else 'lower'} than {word}, so one pavan costs ₹{pg.inr(abs(tdiff) * 8)} {'more' if tdiff > 0 else 'less'} today.")
    lead = (f"The Kerala 22K gold rate {('yesterday, ' if exact else 'on ')}{dl(prev)}, was ₹{pg.inr(y)} per gram, which is ₹{pg.inr(y8)} for one pavan (8 g). {mvtxt} {tcmp}")
    last = keys[-10:][::-1]
    rows = []
    allk = sorted(days)
    for d in last:
        i = allk.index(d)
        c = days[d] - days[allk[i - 1]] if i else 0
        cs = "–" if c == 0 else (f"▲ ₹{pg.inr(c)}" if c > 0 else f"▼ ₹{pg.inr(-c)}")
        rows.append(f"<tr><td>{dl(d)}{' (yesterday)' if d == prev and exact else ''}</td><td>₹{pg.inr(days[d])}</td><td>₹{pg.inr(days[d] * 8)}</td><td>{cs}</td></tr>")
    win = keys[-30:]
    hi_d = max(win, key=lambda d: (days[d], d)); lo_d = min(win, key=lambda d: (days[d], d))
    rng = (f"In the last {len(win)} days we saved before today, the highest 22K rate was ₹{pg.inr(days[hi_d])} per gram on {dl(hi_d)} and the lowest was ₹{pg.inr(days[lo_d])} on {dl(lo_d)}. "
           f"{dl(prev)} was ₹{pg.inr(days[hi_d] - y)} below that high and ₹{pg.inr(y - days[lo_d])} above that low.")
    faqs = [
        ("What was the gold rate in Kerala yesterday?",
         f"On {dl(prev)} the 22K rate was ₹{pg.inr(y)} per gram and ₹{pg.inr(y8)} per pavan (8 g). 24K and past 18K values are worked out from the 22K rate; see the method page."),
        ("Did the gold rate go up or down yesterday?", mvtxt + " Rates can also move inside a day; the table shows the last rate we saved for each day."),
        ("Why is yesterday's rate different from today's?", tcmp + " Kerala jewellers follow a daily board rate that follows world gold and the dollar-rupee rate, so it can change from one day to the next, and sometimes within the day."),
        ("Is yesterday's rate the final rate of the day?",
         "It is the last rate we saved for that day. If the rate changed during the day, an earlier check may differ. The AKGSMA page shows each check of the day."),
        ("Where can I see older gold rates?",
         "The history page lists every day we have saved, and each month has its own page with a day-by-day table."),
    ]
    node, faq_html = _faq(faqs)
    mslug = f"gold-rate-kerala-{_dt.date.fromisoformat(prev).strftime('%B').lower()}-{prev[:4]}.html"
    mlink = f' · <a href="{mslug}">Gold rate in Kerala, {_dt.date.fromisoformat(prev).strftime("%B %Y")}</a>' if os.path.exists(mslug) else ""
    main = f"""<p class="crumb"><a href="./">Home</a> › Gold rate yesterday</p>
<h1>Gold Rate Yesterday in Kerala</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>Yesterday and today (22K)</h2>
{_table([f"<tr><td>{dl(prev)}</td><td>₹{pg.inr(y)}</td><td>₹{pg.inr(y8)}</td></tr>", f"<tr><td>{dl(date)} (today)</td><td>₹{pg.inr(rate)}</td><td>₹{pg.inr(t8)}</td></tr>"], ["Date", "Per gram", "Per pavan (8 g)"])}
<p class="small">Per-gram rate rounded to the whole rupee; pavan is the per-gram rate times 8. The figure for a day is the last rate we saved for that day.</p>

<h2>Gold rate in Kerala, last 10 days</h2>
{_table(rows, ["Date", "22K per gram", "Per pavan", "Change from day before"], "sm m")}

<h2>Yesterday against the last 30 days</h2>
<p>{esc(rng)}</p>

<div class="box"><a class="btn" href="./">See today's gold rate</a><p class="small">22K, 24K and 18K rates, charts and the calculator.</p></div>

<h2>Questions about yesterday's gold rate</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="gold-rate-history.html">Kerala gold rate history</a> · <a href="akgsma-gold-rate-today.html">AKGSMA gold rate today</a> · <a href="gold-rate-1-pavan-kerala.html">1 pavan gold rate</a> · <a href="highest-gold-rate-kerala.html">Highest gold rate in Kerala</a>{mlink}. Rates are indicative; your jeweller's final price can differ.</p>"""
    return _page(base, YESTERDAY_SLUG, title, desc, updated, [node], "Gold rate yesterday", main)


G916_SLUG = "gold-rate-916-kerala.html"


def gold916(base, rate, date, updated, days):
    """'916 gold rate today' page: the 22K board rate under its 916 name, what 916 means, 916 vs KDM vs hallmark, 30-day position, bill example."""
    keys = sorted(k for k in days if k <= date)
    if len(keys) < 7:
        return None
    r24 = rc.gram(rate, 24)
    g8, g10 = rate * 8, rate * 10
    dl = lambda d: pg.dlabel(d, "en")
    win = keys[-30:]
    avg = round(sum(days[d] for d in win) / len(win))
    hi_d = max(win, key=lambda d: (days[d], d)); lo_d = min(win, key=lambda d: (days[d], d))
    vs = rate - avg
    vs_txt = "the same as" if vs == 0 else f"₹{pg.inr(abs(vs))} per gram {'above' if vs > 0 else 'below'}"
    title = f"916 Gold Rate Today in Kerala: Price ₹{pg.inr(rate)}/g, Pavan ₹{pg.inr(g8)}"
    desc = (f"916 gold rate in Kerala today ({dl(date)}): ₹{pg.inr(rate)} per gram, ₹{pg.inr(g8)} per pavan. "
            "What 916 means, 916 vs 24K, KDM and hallmark gold, and how to check a piece.")
    lead = (f"The 916 gold rate (price) in Kerala on {dl(date)} is ₹{pg.inr(rate)} per gram, ₹{pg.inr(g8)} for one pavan (8 g) and ₹{pg.inr(g10)} for 10 g. "
            "916 is the purity mark for 22 carat gold, so this is the same rate as the 22K board rate.")
    wts = [("1 gram", 1), ("4 grams (half pavan)", 4), ("8 grams (1 pavan)", 8), ("10 grams", 10), ("16 grams (2 pavan)", 16)]
    rows_w = [f"<tr><td>{n}</td><td>₹{pg.inr(rate * k)}</td></tr>" for n, k in wts]
    last7 = keys[-7:][::-1]
    rows7 = [f"<tr><td>{dl(d)}{' (today)' if d == date else ''}</td><td>₹{pg.inr(days[d])}</td><td>₹{pg.inr(days[d] * 8)}</td></tr>" for d in last7]
    mk = round(g8 * 0.10); gst = round((g8 + mk) * 0.03); tot = g8 + mk + gst
    faqs = [
        ("What is 916 gold?",
         "916 is the fineness mark for 22 carat gold: 916 parts of pure gold in 1,000, or 91.6%. The rest is other metal, mostly copper or silver, which makes the gold hard enough for daily jewellery."),
        ("Is 916 gold the same as 22K gold?",
         f"Yes. 22 carat means 22 parts gold in 24, which is 91.67%, and its mark is 916. That is why the 916 rate and the 22K rate are the same number: ₹{pg.inr(rate)} per gram today."),
        ("Is 916 gold the same as KDM gold?",
         "No. KDM is a trade name for jewellery soldered with cadmium, which is not an official BIS category. Jewellery with cadmium solder cannot get a BIS hallmark under current norms. 916 only describes purity. Buy BIS hallmarked pieces, and ask the jeweller if you are offered anything described as KDM."),
        ("Is a piece stamped 916 certified?",
         "Not by itself. A 916 stamp says what the jeweller claims about purity. Look for the full BIS hallmark: the BIS logo, the purity mark (22K916), the assay centre mark, the jeweller's mark and the 6-character HUID."),
        ("Is the 916 gold rate the same in every Kerala district?",
         "Kerala jewellers mostly follow one daily board rate, so the 916 rate is the same in Kochi, Kozhikode, Thiruvananthapuram and every other district. Making charges, offers and GST make the bills differ."),
        ("How much cheaper is 916 gold than 24K?",
         f"Today 24K works out to about ₹{pg.inr(r24)} per gram, which is ₹{pg.inr(r24 - rate)} more than 916 gold at ₹{pg.inr(rate)}. The 24K figure is worked out from the 22K rate, not quoted by the board."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › 916 gold rate today</p>
<h1>916 Gold Rate Today in Kerala</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>916 gold price by weight today</h2>
{_table(rows_w, ["Weight", "916 (22K) rate"])}
<p class="small">Gold value only. Per-gram rate rounded to the whole rupee; other weights are that rate times the grams. Making charge, 3% GST and hallmarking fee are extra.</p>

<h2>What 916 means</h2>
<p>Gold purity is counted in parts of 24 (carat) or parts per thousand (fineness). 22 carat is 22 parts gold in 24, which is 91.67%, and the fineness mark for 22 carat is 916. Pure 24 carat gold is marked 999. The 916 rate is therefore the price of jewellery-grade gold, and it is 22 ÷ 24, about 91.7%, of the 24K price per gram.</p>

<h2>916 vs KDM vs hallmark gold</h2>
<ul class="list">
<li><strong>916</strong> is a purity: 91.6% gold, the same as 22K.</li>
<li><strong>Hallmark</strong> is certification: the BIS mark that shows the purity was tested and registered. A piece can be 916 and still lack a hallmark, so look for the mark.</li>
<li><strong>KDM</strong> is an old trade name for jewellery soldered with cadmium. It is not an official BIS category, and such jewellery cannot be hallmarked under current norms. If a shop offers it, ask how it is certified before you pay.</li>
</ul>
<p>For how to read a hallmark and the 6-character HUID, see <a href="blog/hallmark-huid-gold-jewellery-kerala.html">the BIS hallmark and HUID check</a>.</p>

<h2>916 gold rate against the last 30 days</h2>
<p>Today's 916 rate is {vs_txt} the {len(win)}-day average of ₹{pg.inr(avg)} per gram. The highest in that period was ₹{pg.inr(days[hi_d])} on {dl(hi_d)} and the lowest was ₹{pg.inr(days[lo_d])} on {dl(lo_d)}.</p>
{_table(rows7, ["Date", "916 per gram", "Per pavan"], "sm m")}

<h2>A 916 jewellery bill: one pavan</h2>
<p>At today's rate, one pavan (8 g) of 916 gold is ₹{pg.inr(g8)}. With a 10% making charge (₹{pg.inr(mk)}) and 3% GST on the total (₹{pg.inr(gst)}), the bill comes to about ₹{pg.inr(tot)}. Making charges differ from shop to shop; use the <a href="./#s-calc">jewellery price calculator</a> for your own weight and charge.</p>

<div class="box"><a class="btn" href="./">See today's full gold rate</a><p class="small">22K, 24K and 18K rates, charts and the calculator.</p></div>

<h2>Questions about 916 gold</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="gold-rate-24-carat-kerala.html">24 carat gold rate today</a> · <a href="guide-22k-916-vs-24k-vs-18k-gold-kerala.html">22K, 916, 24K and 18K compared</a> · <a href="gold-rate-1-pavan-kerala.html">1 pavan gold rate</a> · <a href="gold-rate-1-gram-22k-today.html">1 gram gold rate</a> · <a href="akgsma-gold-rate-today.html">AKGSMA gold rate today</a>. Rates are indicative; your jeweller's final price can differ.</p>"""
    return _page(base, G916_SLUG, title, desc, updated, [node], "916 gold rate today", main)


G24_SLUG = "gold-rate-24-carat-kerala.html"


def gold24(base, rate, date, updated, days):
    """'24 carat gold rate today' page: 24K worked out from the 22K board rate (999 purity), by weight, 30-day position, coins and bars."""
    keys = sorted(k for k in days if k <= date)
    if len(keys) < 7:
        return None
    r24 = rc.gram(rate, 24)
    k24 = lambda d: r24 if d == date else rc.gram(days[d], 24)
    g8, g10 = r24 * 8, r24 * 10
    dl = lambda d: pg.dlabel(d, "en")
    win = keys[-30:]
    avg = round(sum(k24(d) for d in win) / len(win))
    hi_d = max(win, key=lambda d: (k24(d), d)); lo_d = min(win, key=lambda d: (k24(d), d))
    vs = r24 - avg
    vs_txt = "the same as" if vs == 0 else f"₹{pg.inr(abs(vs))} per gram {'above' if vs > 0 else 'below'}"
    title = f"24 Carat Gold Rate Today in Kerala: ₹{pg.inr(r24)}/g"
    desc = (f"24 carat gold rate in Kerala today ({dl(date)}): ₹{pg.inr(r24)} per gram, ₹{pg.inr(g8)} per 8 g, ₹{pg.inr(g10)} per 10 g. "
            "999 purity, coins and bars, and how 24K is worked out.")
    lead = (f"The 24 carat gold rate in Kerala on {dl(date)} works out to ₹{pg.inr(r24)} per gram, ₹{pg.inr(g8)} for 8 g (one pavan weight) and ₹{pg.inr(g10)} for 10 g. "
            "It is calculated from the 22K board rate; the board itself does not quote 24K.")
    wts = [("1 gram", 1), ("2 grams", 2), ("4 grams", 4), ("8 grams", 8), ("10 grams", 10), ("50 grams", 50), ("100 grams", 100)]
    rows_w = [f"<tr><td>{n}</td><td>₹{pg.inr(r24 * k)}</td><td>₹{pg.inr(rate * k)}</td></tr>" for n, k in wts]
    last7 = keys[-7:][::-1]
    rows7 = [f"<tr><td>{dl(d)}{' (today)' if d == date else ''}</td><td>₹{pg.inr(k24(d))}</td><td>₹{pg.inr(k24(d) * 10)}</td></tr>" for d in last7]
    gst = round(g8 * 0.03)
    faqs = [
        ("What is the 24 carat gold rate in Kerala today?",
         f"About ₹{pg.inr(r24)} per gram on {dl(date)}, which is ₹{pg.inr(g10)} for 10 g. It is worked out from the 22K board rate, so a seller's quoted price for a coin or bar can differ."),
        ("Is 24K gold the same as 999 gold?",
         "24 carat is the name for pure gold, and coins and bars are commonly marked 999, meaning 999 parts gold in 1,000. Check the mark on the piece and on the bill."),
        ("Can jewellery be made in 24K gold?",
         "Pure gold is soft, so everyday jewellery is usually made in 22K (916) or 18K. 24K is mostly bought as coins and bars."),
        ("Why is 24K gold costlier than 22K?",
         f"It has more gold in it. Today 24K is ₹{pg.inr(r24 - rate)} per gram more than 22K, which is ₹{pg.inr(rate)}."),
        ("Is GST added to 24K gold coins?",
         "Yes. 3% GST is charged on gold, so add it to the price above. A seller may also add a making or packing charge."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › 24 carat gold rate today</p>
<h1>24 Carat Gold Rate Today in Kerala</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>24K gold price by weight today</h2>
{_table(rows_w, ["Weight", "24K rate", "22K rate"])}
<p class="small">Gold value only. 24K per gram is rounded to the whole rupee; other weights are that rate times the grams. 3% GST and any making charge are extra.</p>

<h2>How the 24K rate is worked out</h2>
<p>22 carat means 22 parts gold in 24. So the 24K rate is the 22K board rate × 24 ÷ 22: today ₹{pg.inr(rate)} × 24 ÷ 22 = ₹{pg.inr(r24)} per gram. See the <a href="guide-22k-916-vs-24k-vs-18k-gold-kerala.html">22K, 24K and 18K comparison</a>.</p>

<h2>24K gold rate against the last 30 days</h2>
<p>Today's 24K rate is {vs_txt} the {len(win)}-day average of ₹{pg.inr(avg)} per gram. The highest in that period was ₹{pg.inr(k24(hi_d))} on {dl(hi_d)} and the lowest was ₹{pg.inr(k24(lo_d))} on {dl(lo_d)}.</p>
{_table(rows7, ["Date", "24K per gram", "24K per 10 g"], "sm m")}

<h2>Buying 24K coins and bars</h2>
<p>An 8 g gold coin has a gold value of about ₹{pg.inr(g8)} today; 3% GST on that is ₹{pg.inr(gst)}, so about ₹{pg.inr(g8 + gst)} before any coin charge. Before paying, check the purity and weight on the bill and ask what price the seller will give if you sell it back.</p>

<div class="box"><a class="btn" href="./">See today's full gold rate</a><p class="small">22K, 24K and 18K rates, charts and the calculator.</p></div>

<h2>Questions about 24 carat gold</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="gold-rate-916-kerala.html">916 (22K) gold rate</a> · <a href="gold-rate-1-gram-22k-today.html">1 gram gold rate</a> · <a href="gold-rate-1-pavan-kerala.html">1 pavan gold rate</a> · <a href="gold-rate-history.html">Gold rate history</a>. Rates are indicative; your jeweller's final price can differ.</p>"""
    return _page(base, G24_SLUG, title, desc, updated, [node], "24 carat gold rate today", main)


MAKING_SLUG = "making-charge-calculator-kerala.html"


def _quote(rate, w, kind, val, wast):
    """One jeweller's bill: gold + wastage (extra weight) + making + 3% GST on the total. Whole-rupee rounding, halves up (same as the page script)."""
    r = lambda x: int(x + 0.5)
    gold = r(rate * w)
    wv = r(rate * w * wast / 100)
    mk = r(gold * val / 100) if kind == "pct" else r(val * w)
    gst = r((gold + wv + mk) * 0.03)
    return dict(gold=gold, wast=wv, making=mk, gst=gst, total=gold + wv + mk + gst)


def making(base, rate, date, updated):
    """Making-charge calculator that compares two jewellers' quotes (percentage or per-gram, plus wastage), with a worked example and a checklist."""
    w = 8
    a = _quote(rate, w, "pct", 10, 0)
    b = _quote(rate, w, "gram", 800, 2)
    diff = abs(a["total"] - b["total"])
    cheaper = "Shop A" if a["total"] < b["total"] else ("Shop B" if b["total"] < a["total"] else "Neither")
    title = "Gold Making Charge Calculator Kerala: Compare Two Jewellers"
    desc = (f"Compare two jewellery quotes in rupees: making charge as a percentage or per gram, wastage and 3% GST, at today's 22K rate of ₹{pg.inr(rate)} per gram.")
    lead = (f"Two jewellers can quote the same piece in different ways, one as a percentage and one as rupees per gram, with or without wastage. "
            f"Enter both quotes below to see the final bill for each in rupees at today's 22K rate of ₹{pg.inr(rate)} per gram ({pg.dlabel(date, 'en')}).")
    def fld(i, label, val, kind="number", extra='min="0" step="0.1" inputmode="decimal"'):
        return f'<label>{label}<input id="{i}" type="{kind}" value="{val}" {extra}></label>'
    def shop(k, nm, t, v, wv):
        sel = f'<label>How the making charge is quoted<select id="mc-{k}t"><option value="pct"{" selected" if t == "pct" else ""}>Percentage of gold value (%)</option><option value="gram"{" selected" if t == "gram" else ""}>Rupees per gram (₹/g)</option></select></label>'
        return (f'<div class="mc-s"><h3>{nm}</h3><div class="cc-f">{sel}{fld(f"mc-{k}v", "Making charge", v)}{fld(f"mc-{k}w", "Wastage (% of weight, 0 if none)", wv)}</div>'
                f'<div class="cc-o" aria-live="polite"><div><span>Gold value</span><b id="mc-{k}g">–</b></div><div><span>Wastage</span><b id="mc-{k}x">–</b></div>'
                f'<div><span>Making charge</span><b id="mc-{k}m">–</b></div><div><span>GST at 3%</span><b id="mc-{k}s">–</b></div>'
                f'<div class="cc-t"><span>Final bill</span><b id="mc-{k}T">–</b></div></div></div>')
    calc = f"""<section class="cc" id="mc-calc" aria-labelledby="mc-h">
<h2 id="mc-h">Compare two making-charge quotes</h2>
<p class="small">The values filled in are an example. Replace them with the quotes you were given.</p>
<div class="cc-f">{fld("mc-w", "Weight of the piece (g)", w)}{fld("mc-r", "22K rate per gram (₹)", rate, extra='min="0" step="1" inputmode="decimal"')}</div>
<div class="mc-grid">{shop("a", "Shop A", "pct", 10, 0)}{shop("b", "Shop B", "gram", 800, 2)}</div>
<p class="mc-d" id="mc-diff" aria-live="polite">–</p>
<p class="small">How it is worked out: gold value = weight × rate. Wastage is added as extra weight at the same rate. A percentage making charge is taken on the gold value of the piece's weight; a per-gram charge is rupees × weight. GST is 3% of gold, wastage and making together. Ask each jeweller whether their wastage and making charge are calculated the same way, because the order changes the total slightly. Stone weight and stone charges, hallmarking fees and discounts are not included.</p>
<script>(function(){{var $=function(i){{return document.getElementById(i)}};
function f(n){{return "₹"+Math.round(n).toString().replace(/\\B(?=(\\d{{2}})*\\d{{3}}(?!\\d))/g,",")}}
function q(k){{var w=+$("mc-w").value||0,r=+$("mc-r").value||0,t=$("mc-"+k+"t").value,v=+$("mc-"+k+"v").value||0,x=+$("mc-"+k+"w").value||0,R=function(n){{return Math.floor(n+0.5)}};
var g=R(r*w),wv=R(r*w*x/100),mk=t==="pct"?R(g*v/100):R(v*w),s=R((g+wv+mk)*0.03),T=g+wv+mk+s;
$("mc-"+k+"g").textContent=f(g);$("mc-"+k+"x").textContent=f(wv);$("mc-"+k+"m").textContent=f(mk);$("mc-"+k+"s").textContent=f(s);$("mc-"+k+"T").textContent=f(T);return T}}
function c(){{var a=q("a"),b=q("b"),d=Math.abs(a-b),e=$("mc-diff");
e.textContent=d===0?"Both quotes give the same final bill.":(a<b?"Shop A":"Shop B")+" is "+f(d)+" cheaper for this piece."}}
["mc-w","mc-r","mc-at","mc-av","mc-aw","mc-bt","mc-bv","mc-bw"].forEach(function(i){{$(i).addEventListener("input",c)}});c()}})();</script>
</section>"""
    rows = [f"<tr><td>{k}</td><td>₹{pg.inr(v)}</td><td>₹{pg.inr(vb)}</td></tr>" for k, v, vb in
            [("Gold value (8 g)", a["gold"], b["gold"]), ("Wastage", a["wast"], b["wast"]), ("Making charge", a["making"], b["making"]),
             ("GST at 3%", a["gst"], b["gst"]), ("Final bill", a["total"], b["total"])]]
    faqs = [
        ("What is a normal making charge in Kerala?",
         "Nobody sets one. Published India-wide guides report making charges of roughly 3% to 25% of the gold value, with plain machine-made pieces at the low end and hand-finished bridal work at the high end. We do not publish Kerala shop-level charges, so compare quotes for the same weight and design from two or three shops."),
        ("Is 3% GST charged on the whole jewellery bill?",
         "Yes. The CBIC (GST Council) FAQ for the gems and jewellery sector says GST is 3% of the total transaction value of jewellery, whether or not the making charge is shown separately. The 5% rate you may read about applies to job-work charges between a jeweller and a workshop, not to your bill."),
        ("What is wastage in a jewellery bill?",
         "Wastage is gold lost while making the piece, billed as extra weight. Some jewellers include it in the making charge and some add it separately. One guide says wastage is generally 5% to 10% of the weight; ask your jeweller whether it is billed and at what percentage."),
        ("Should I compare percentage quotes with per-gram quotes?",
         f"Convert both to rupees for your weight. At today's ₹{pg.inr(rate)} per gram, a ₹800 per gram making charge is about {800 / rate * 100:.1f}% of the gold value, and ₹1,000 per gram is about {1000 / rate * 100:.1f}%. The calculator above does the conversion for you."),
        ("Does the making charge change when the gold rate changes?",
         "A percentage making charge moves with the daily rate because it is a share of the gold value. A per-gram charge stays the same in rupees."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › Making charge calculator</p>
<h1>Gold Making Charge Calculator for Kerala</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}
{calc}

<h2>Worked example: one pavan, two quotes</h2>
<p>One pavan is 8 g. At ₹{pg.inr(rate)} per gram the gold alone is ₹{pg.inr(a["gold"])}. Shop A quotes a 10% making charge and no wastage. Shop B quotes ₹800 per gram and 2% wastage. The percentage looks bigger and the per-gram figure looks smaller, so only the rupee totals show the difference. These quotes are an example, not any shop's terms.</p>
{_table(rows, ["For 8 g", "Shop A: 10%", "Shop B: ₹800/g + 2% wastage"])}
<p>{esc(cheaper + (" is cheaper by ₹" + pg.inr(diff) + " in this example." if diff else " is cheaper; the bills are equal."))} Change the numbers above to test your own quotes.</p>

<h2>Questions to ask your jeweller</h2>
<ul class="list">
<li>Is the making charge a percentage or rupees per gram, and on which weight and value?</li>
<li>Is wastage billed separately? If yes, at what percentage?</li>
<li>Does the piece carry the BIS hallmark and HUID, and what is the hallmarking fee on the bill? See <a href="blog/hallmark-huid-gold-jewellery-kerala.html">the BIS hallmark and HUID check</a>.</li>
<li>For studded pieces, are the stone weight and stone charge listed separately from the gold weight?</li>
<li>Is GST shown as 3% on the total, with gold rate, weight, making charge and discount written on the invoice?</li>
<li>What are the terms for exchanging old gold or selling the piece back? See <a href="blog/selling-old-gold-kerala-fair-price.html">selling old gold in Kerala</a>.</li>
</ul>

<h2>What published guides say</h2>
<p>These are India-wide figures from consumer-finance guides and the official GST FAQ, not Kerala shop prices. Making charges are reported at roughly 3% to 25% of the gold value (<a href="https://www.bankbazaar.com/gold-rate/making-and-wastage-charges-gold-jewellery.html" rel="noopener" target="_blank">BankBazaar</a>), or about ₹200 to ₹600 per gram when quoted per gram (<a href="https://www.adityabirlacapital.com/abc-of-money/gold-making-charges" rel="noopener" target="_blank">Aditya Birla Capital</a>). Studded and wedding jewellery is reported to cost more than plain pieces. GST on jewellery is 3% of the total transaction value, whether or not the making charge is shown separately, according to the <a href="https://gstcouncil.gov.in/sites/default/files/2024-02/sectoral-fq-gems-jewellery.pdf" rel="noopener" target="_blank">CBIC (GST Council) FAQ for gems and jewellery</a>. For a longer guide see <a href="blog/making-charge-gold-jewellery-kerala.html">Making charge in Kerala: what is normal</a>.</p>

<div class="box"><a class="btn" href="./">See today's gold rate</a><p class="small">22K, 24K and 18K rates, charts and the price calculator.</p></div>

<h2>Questions about making charges</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="guide-gold-jewellery-price-calculation-kerala.html">How jewellery price is calculated</a> · <a href="gold-rate-1-pavan-kerala.html">1 pavan gold rate</a> · <a href="gold-rate-916-kerala.html">916 gold rate</a> · <a href="akgsma-gold-rate-today.html">AKGSMA gold rate today</a>. Rates are indicative; your jeweller's final price can differ.</p>"""
    return _page(base, MAKING_SLUG, title, desc, updated, [node], "Making charge calculator", main)


SILVER_SLUG = "silver-rate-kerala-today.html"


def silver(base, updated):
    """Silver rate page: the AKGSMA board's own silver price per gram (read from akgsma.com by the rate bot), weights, history, bill example."""
    sd = {k: v for k, v in (DATA.get("silver_days") or {}).items() if v}
    if not sd:
        return None
    keys = sorted(sd)
    date = keys[-1]
    r = sd[date]
    dl = lambda d: pg.dlabel(d, "en")
    prev = sd[keys[-2]] if len(keys) > 1 else None
    title = f"Silver Rate Today in Kerala: ₹{pg.inr(r)}/g, 1 Kg ₹{pg.inr(r * 1000)} (AKGSMA)"
    desc = (f"Silver rate in Kerala today ({dl(date)}): ₹{pg.inr(r)} per gram, ₹{pg.inr(r * 10)} per 10 g and ₹{pg.inr(r * 1000)} per kg, "
            "the All Kerala Gold and Silver Merchants Association (AKGSMA) board rate. Weights, history and how to work out a bill.")
    chg = ""
    if prev is not None and prev != r:
        chg = f" That is ₹{pg.inr(abs(r - prev))} {'higher' if r > prev else 'lower'} per gram than the previous rate on record ({dl(keys[-2])})."
    elif prev is not None:
        chg = f" It is unchanged from the previous rate on record ({dl(keys[-2])})."
    lead = (f"The silver rate in Kerala on {dl(date)} is ₹{pg.inr(r)} per gram, which is ₹{pg.inr(r * 10)} for 10 g, ₹{pg.inr(r * 100)} for 100 g and "
            f"₹{pg.inr(r * 1000)} for 1 kg. This is the figure the All Kerala Gold and Silver Merchants Association (AKGSMA) lists as its silver rate.{chg}")
    wts = [("1 gram", 1), ("8 grams", 8), ("10 grams", 10), ("100 grams", 100), ("500 grams", 500), ("1 kilogram", 1000)]
    rows_w = [f"<tr><td>{n}</td><td>₹{pg.inr(r * k)}</td></tr>" for n, k in wts]
    hist = keys[-14:][::-1]
    rows_h = []
    for d in hist:
        i = keys.index(d)
        p = sd[keys[i - 1]] if i else None
        ch = "-" if p is None else ("no change" if p == sd[d] else f"{'+' if sd[d] > p else '-'}₹{pg.inr(abs(sd[d] - p))}")
        rows_h.append(f"<tr><td>{dl(d)}{' (latest)' if d == date else ''}</td><td>₹{pg.inr(sd[d])}</td><td>{ch}</td></tr>")
    amt = r * 100
    mk = round(amt * 0.10); gst = round((amt + mk) * 0.03); tot = amt + mk + gst
    faqs = [
        ("What is the silver rate in Kerala today?",
         f"The AKGSMA board lists silver at ₹{pg.inr(r)} per gram on {dl(date)}. That is ₹{pg.inr(r * 10)} for 10 grams and ₹{pg.inr(r * 1000)} for a kilogram, before GST and making charge."),
        ("Who sets the silver rate in Kerala?",
         "The All Kerala Gold and Silver Merchants Association (AKGSMA) publishes a daily gold rate and a silver rate per gram on its website, and Kerala jewellers mostly follow the board's figures. We read the silver figure from that page and show it here."),
        ("Is the silver rate the same in every district?",
         "Shops usually follow the board rate, so the base rate is the same in Kochi, Kozhikode, Thrissur, Thiruvananthapuram and the other districts. What differs from shop to shop is the making charge, the offers and the buy-back terms."),
        ("Does the silver rate include GST?",
         "No. The board rate is the metal rate only. Silver jewellery and articles carry 3% GST, charged on the value including the making charge, so the bill comes to more than weight times rate."),
        ("What is the difference between 999 silver and 925 sterling silver?",
         "999 is fine silver, 99.9% pure and soft, used for coins and bars. 925 is sterling silver, 92.5% silver mixed with copper or another metal for strength, which is why most jewellery and anklets use it. The AKGSMA page lists a plain silver rate and has a separate line for 925 hallmarked silver, which may show NA. Ask the shop which purity it is quoting."),
        ("How do I work out the price of a silver anklet or utensil?",
         f"Multiply the weight by the rate, add the making charge, then add 3% GST on the total. For example, 100 g at today's rate is ₹{pg.inr(amt)}; with a 10% making charge (₹{pg.inr(mk)}) and 3% GST (₹{pg.inr(gst)}) the bill is about ₹{pg.inr(tot)}. The 10% is only an example: making charges for silver vary by design."),
    ]
    node, faq_html = _faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › Silver rate today</p>
<h1>Silver Rate Today in Kerala</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}

<h2>Silver price by weight today</h2>
{_table(rows_w, ["Weight", "Silver rate"])}
<p class="small">Metal value at the AKGSMA silver rate of ₹{pg.inr(r)} per gram, dated {dl(date)}. Making charge and 3% GST are extra.</p>

<h2>Silver rate history</h2>
<p>These are the silver rates the AKGSMA board listed, recorded by this site each day it was checked. The table grows daily.</p>
{_table(rows_h, ["Date", "Silver per gram", "Change"], "sm m")}

<h2>A silver bill: 100 grams</h2>
<p>At ₹{pg.inr(r)} per gram, 100 g of silver is ₹{pg.inr(amt)}. With an example 10% making charge (₹{pg.inr(mk)}) and 3% GST on the total (₹{pg.inr(gst)}), the bill comes to about ₹{pg.inr(tot)}. Shops differ on making charge, so compare quotes before you buy; the <a href="making-charge-calculator-kerala.html">making charge calculator</a> shows how two quotes compare.</p>

<h2>Buying silver in Kerala</h2>
<ul class="list">
<li><strong>Ask for the purity.</strong> 999 fine silver and 925 sterling are priced differently, so the shop should say which one it is quoting.</li>
<li><strong>Get a proper bill</strong> that lists weight, purity, rate, making charge and GST.</li>
<li><strong>Weigh the piece.</strong> Stones, locks and fittings can be counted in the weight, so ask whether the quoted weight is net silver.</li>
<li><strong>Ask about exchange and buy-back,</strong> and how much is deducted when you sell silver back.</li>
</ul>

<div class="box"><a class="btn" href="./">See today's gold rate</a><p class="small">22K, 24K and 18K gold from the same AKGSMA board, with charts and the calculator.</p></div>

<h2>Silver buying guide: purity and hallmark</h2>
<p>Two silver pieces of the same weight can hold very different amounts of silver. The hallmark tells you how much. The Indian standard, IS 2112:2025, has seven purity grades:</p>
<ul class="list">
<li><strong>999, 990, 970:</strong> 99.9%, 99% and 97% silver.</li>
<li><strong>958 and 925:</strong> 95.8% and 92.5% silver. 925 is called sterling.</li>
<li><strong>835 and 800:</strong> 83.5% and 80% silver.</li>
</ul>
<p>Most hallmarked anklets are 800 grade, so do not assume an anklet is sterling. Ask which grade you are paying for.</p>
<h3>How to check a hallmarked piece</h3>
<p>Silver hallmarking is voluntary. Since 1 September 2025, a silver article that is hallmarked must carry a six-character HUID code, along with the BIS mark with the word SILVER and the purity grade. Enter the code in the BIS Care app (Verify HUID) and compare the article type and purity with the piece in your hand.</p>
<h3>Pure silver content: a quick calculation</h3>
<p>Multiply the weight by the grade. A 100 g piece marked 925 holds 92.5 g of silver; marked 800, it holds 80 g. Use this when you compare two quotes.</p>
<h3>Looking after silver</h3>
<p>Silver darkens with air, moisture, sweat and perfume. Wipe it dry after wearing, keep it in a closed pouch away from damp, and clean it with a soft cloth. Ask your jeweller before using a chemical dip on pieces with stones or enamel.</p>
<h3>Can you borrow against silver?</h3>
<p>Yes, from lenders regulated by the Reserve Bank of India that offer it. RBI rules cap pledged silver ornaments at 10 kg and silver coins at 500 g per borrower. The same loan-to-value limits as for gold apply: see <a href="blog/gold-loan-vs-selling-gold-kerala.html">gold loan or selling gold</a>.</p>
<p class="note">Sources: <a href="https://pib.gov.in/PressReleasePage.aspx?PRID=2198764" rel="noopener">Press Information Bureau on silver hallmarking</a> and <a href="https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12859" rel="noopener">RBI lending directions, 2025</a>.</p>

<h2>Questions about the silver rate</h2>
<div class="faq">{faq_html}</div>
<p class="small">More: <a href="akgsma-gold-rate-today.html">AKGSMA gold rate today</a> · <a href="gold-rate-1-pavan-kerala.html">1 pavan gold rate</a> · <a href="gold-rate-yesterday-kerala.html">Gold rate yesterday</a> · <a href="gold-guides.html">All gold guides</a></p>"""
    return _page(base, SILVER_SLUG, title, desc, updated, [node], "Silver rate today", main)


NEWS_SLUG = "gold-rate-news-kerala.html"


ART = {
    "gold": ("Gold", "#3a2c08", "#8F6608", '<g fill="#EBCB78" stroke="#8F6608" stroke-width="2"><path d="M118 78l12-26h44l12 26z"/><path d="M186 78l12-26h44l12 26z"/><path d="M152 50l12-26h44l12 26z"/></g>'),
    "silver": ("Silver", "#232a31", "#66727e", '<g fill="#DDE3E9" stroke="#66727e" stroke-width="2"><path d="M118 78l12-26h44l12 26z"/><path d="M186 78l12-26h44l12 26z"/><path d="M152 50l12-26h44l12 26z"/></g>'),
    "markets": ("Markets", "#08241b", "#1c5c45", '<path d="M70 74l40-18 34 10 46-34 36 14 62-30" fill="none" stroke="#EBCB78" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'),
}
NEWS_IMG = {"gold": "Kerala gold news: newspaper with fine gold bars and coins",
            "silver": "Kerala silver news: newspaper with fine silver bars and coins"}
NEWS_CSS = """<style>.nf{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 4px}.nf button{font:600 14px/1 inherit;padding:10px 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--text);cursor:pointer}.nf button[aria-pressed=true]{background:var(--hero);color:var(--hero-ink)}
.nc{display:block;border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--card);margin:12px 0;text-decoration:none;color:var(--text)}.nc[hidden]{display:none!important}.nc{display:flex;gap:12px;align-items:flex-start;padding:10px}.nc svg,.nc img{flex:none;width:92px;height:92px;border-radius:10px}.nc div{min-width:0}.nc small{display:block;color:var(--gold);font-weight:700;font-size:12px}.nc b{display:block;margin-top:4px;line-height:1.4}</style>"""


def headline_cards(g):
    """Cards for other publishers' headlines: title, source and link only, with our own drawings (no copied text or photos)."""
    import update_global as ug
    out = []
    for n in (g or {}).get("cards") or (g or {}).get("news") or []:
        t, u = n.get("t", ""), n.get("u", "")
        if not t or not u.startswith("https://") or ug.SKIP.search(t):
            continue
        low = t.lower()
        cat = "silver" if "silver" in low else "gold" if ("gold" in low or "bullion" in low) else "markets"
        label, c1, c2, art = ART[cat]
        when = pg.dlabel(n["d"][:10], "en") if n.get("d") else ""
        svg = (f'<svg viewBox="0 0 360 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="360" height="100" fill="{c1}"/>'
               f'<circle cx="300" cy="8" r="90" fill="{c2}" opacity=".55"/>{art}</svg>')
        if cat in NEWS_IMG:
            svg = f'<img src="img/news/kerala-{cat}-news.webp" width="320" height="320" alt="{NEWS_IMG[cat]}" loading="lazy" decoding="async">'
        out.append(f'<a class="nc" data-c="{cat}" href="{esc(u)}" rel="noopener nofollow" target="_blank">{svg}<div><small>{esc(n.get("s", ""))} · {when} · {label}</small><b>{esc(t)}</b></div></a>')
    if not out:
        return ""
    btns = "".join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{v}</button>'
                   for k, v in (("all", "All"), ("gold", "Gold"), ("silver", "Silver"), ("markets", "Markets")))
    return (NEWS_CSS + f'<h2>Gold, silver and market headlines</h2><div class="nf" id="nf">{btns}</div><div id="nl">{"".join(out[:24])}</div>'
            '<p class="small">Headlines belong to their publishers and open on their sites. We have not checked their claims.</p>'
            '<script>document.getElementById("nf").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;var f=b.getAttribute("data-f");'
            'this.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",String(x===b))});'
            'document.querySelectorAll("#nl .nc").forEach(function(c){c.hidden=f!=="all"&&c.getAttribute("data-c")!==f})})</script>')


def news(base, rate, date, updated, days, slots, g=None):
    """One 'gold price news' page: a dated summary for each of the last 30 days, written only from saved rates (no guessed reasons)."""
    keys = sorted(k for k in days if k <= date)
    if len(keys) < 31:
        return None
    val = lambda d: rate if d == date else days[d]
    dl = lambda d: pg.dlabel(d, "en")
    money = lambda v: f"₹{pg.inr(v)}"

    def move(diff, what="per pavan"):
        return "unchanged" if not diff else f"{'up' if diff > 0 else 'down'} {money(abs(diff) * 8)} {what}"

    def on_or_before(d, back):
        cut = (dt.date.fromisoformat(d) - dt.timedelta(days=back)).isoformat()
        prev = [k for k in keys if k <= cut]
        return prev[-1] if prev else None

    def entry(i):
        d, p = keys[i], keys[i - 1]
        v, diff = val(d), val(d) - val(p)
        if diff:
            head = f"Gold price {'rises' if diff > 0 else 'falls'} {money(abs(diff) * 8)} to {money(v * 8)} per pavan"
        else:
            head = f"Gold price unchanged at {money(v * 8)} per pavan"
        text = [f"The 22K rate in Kerala on {dl(d)} was {money(v)} per gram, or {money(v * 8)} per pavan, {move(diff)} from {dl(p)}."]
        sl = slots.get(d, {})
        seq = []
        for k in ("m", "a", "e"):
            x = sl.get(k)
            if x and (not seq or seq[-1] != x):
                seq.append(x)
        if len(seq) > 1:
            text.append("It changed during the day, from " + " to ".join(money(x * 8) for x in seq) + " per pavan.")
        window = [val(k) for k in keys[max(0, i - 29):i + 1]]
        if diff > 0 and v == max(window):
            text.append("This was the highest in 30 recorded days.")
        elif diff < 0 and v == min(window):
            text.append("This was the lowest in 30 recorded days.")
        return d, head, " ".join(text)

    items = [entry(i) for i in range(len(keys) - 1, len(keys) - 31, -1)]
    d0, head0, text0 = items[0]
    compare = []
    for label, back in (("A week earlier", 7), ("A month earlier", 30), ("A year earlier", 365)):
        k = on_or_before(date, back)
        if k:
            compare.append(f"<tr><td>{label} ({dl(k)})</td><td>{money(val(k) * 8)}</td><td>{move(rate - val(k), '')}</td></tr>")
    title = f"Kerala Gold Price News: {money(rate * 8)} per Pavan on {dl(date)}"
    desc = f"Kerala gold price news for {dl(date)}: 22K {money(rate)} per gram, {money(rate * 8)} per pavan, with daily updates for the last 30 days."
    older = "".join(f'<h3 id="d{d}">{dl(d)}: {esc(h)}</h3><p>{esc(t)}</p>' for d, h, t in items[1:])
    main = f"""<p class="crumb"><a href="./">Home</a> › Gold price news</p>
<h1>Kerala Gold Price News</h1>
{pg.stamp_html(updated, "en")}

<h2 id="d{d0}">{dl(d0)}: {esc(head0)}</h2>
<p class="lead">{esc(text0)} In 24K that is {money(rc.gram(rate, 24))} per gram and in 18K {money(rc.gram(rate, 18))} per gram.</p>

{headline_cards(g)}

<h2>Today against earlier dates</h2>
{_table(compare, ["Compared with", "22K per pavan", "Change since then"])}

<h2>Earlier updates</h2>
{older}

<p class="small">These updates are written automatically from the rates saved on this site. They report what the price did, not why. 3% GST and making charges are extra.</p>
<p class="small">More: <a href="gold-rate-history.html">Gold rate history</a> · <a href="akgsma-gold-rate-today.html">AKGSMA gold rate today</a> · <a href="blog/">Blog: analysis and guides</a></p>"""
    return _page(base, NEWS_SLUG, title, desc, updated, [], "Gold price news", main,
                 image=("img/news/kerala-gold-news.jpg", NEWS_IMG["gold"]))


def all_pages(base, rate, date, updated, days, g):
    out = {}
    for slug, page in ((HIGH_SLUG, highest(base, rate, date, updated, days)), (DUBAI_SLUG, dubai(base, rate, date, updated, g, days)), (METHOD_SLUG, methodology(base, rate, date, updated)), (AKGSMA_SLUG, akgsma(base, rate, date, updated, days)), (YESTERDAY_SLUG, yesterday(base, rate, date, updated, days)), (G916_SLUG, gold916(base, rate, date, updated, days)), (G24_SLUG, gold24(base, rate, date, updated, days)), (MAKING_SLUG, making(base, rate, date, updated)), (SILVER_SLUG, silver(base, updated)), (NEWS_SLUG, news(base, rate, date, updated, days, DATA.get("slots", {}) or {}, g))):
        if page:
            out[slug] = page
    return out
