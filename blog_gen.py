"""The Kerala Gold Rate blog: /blog/ index plus one page per post (blog/<slug>.html).
Every post has a generated cover image (img/blog/<slug>.jpg, .webp), a named author (the research team), BlogPosting schema,
a key-points box, a visible FAQ and a sources list. Numbers come from data.json / global.json, so nothing is invented.
Posts are English; the Malayalam site links to them from the home page."""
import html
import json
import re

import blog_covers
import extra_gen as eg
import month_gen as mg
import pages_gen as pg
import ratecalc as rc

AUTHOR = "Kerala Gold Rates Research Team"
DIR = "blog/"
INDEX = "blog/index.html"
SLUG_H = "hallmark-huid-gold-jewellery-kerala"
SLUG_N = "why-kerala-gold-rate-fell-november-2026"
SLUG_S = "selling-old-gold-kerala-fair-price"
SLUG_J = "japan-rate-hike-gold-rate-kerala-december-2026"
SLUG_27 = "gold-rate-2027-kerala-what-to-watch"
PUB_27 = "2026-12-27"
SLUG_W = "wedding-gold-budget-2027-kerala"
PUB_W = "2026-12-29"
PUB_J = "2026-12-18"
SLUG_M = "making-charge-gold-jewellery-kerala"
PUB_M = "2026-12-19"
SLUG_F = "gold-rate-onam-akshaya-tritiya-2026-kerala"
PUB_F = "2026-12-19"
SLUG_18 = "18-carat-gold-rate-kerala"
PUB_18 = "2026-12-25"
SLUG_L = "gold-loan-vs-selling-gold-kerala"
PUB_L = "2026-12-26"
SLUG_I = "iran-strikes-kerala-gold-rate"
PUB_I = "2027-01-02"
SLUG_Y = "kerala-gold-rate-2026-year-review"
PUB_Y = "2027-01-01"
AT26 = "2026-04-19"
ONAM26 = "2026-08-26"
PUBLISHED = "2026-12-17"
HUB = "gold-guides.html"
PAVAN = "gold-rate-1-pavan-kerala.html"
G6 = "guide-festival-wedding-demand-kerala-gold-rate.html"
LISTING = []


def esc(s):
    return html.escape(s, quote=True)


def _abs(s):
    """Blog pages live one folder down, so every relative link becomes root-relative."""
    def fix(m):
        v = m.group(2)
        v = "" if v in ("./", ".") else v
        return f'{m.group(1)}="/{v}"'
    return re.sub(r'(href|src)="(?!https?:|//|/|#|mailto:|tel:|data:)([^"]*)"', fix, s)


def _d(date):
    return pg.dlabel(date, "en")


def _fmt(v):
    return f"{v:,}"


# ---------------------------------------------------------------- post data
def _nov(days):
    nov = [(k, v) for k, v in sorted(days.items()) if k[:7] == "2026-11"]
    if len(nov) < 25:
        return None
    hi = max(nov, key=lambda x: (x[1], x[0]))
    lo = min(nov, key=lambda x: (x[1], x[0]))
    return nov, hi, lo


def _near(series, day):
    ks = [k for k in sorted(series) if k <= day]
    return ks[-1] if ks else None


def posts(rate, date, days, g):
    """Post list: slug, title, short cover title, tag, description, category, motif, dates."""
    out = [
        dict(seo_title="BIS Hallmark and HUID: How to Check Gold in Kerala", slug=SLUG_H, title="BIS Hallmark and HUID on Gold Jewellery: How to Check Before You Buy in Kerala",
             cover="Hallmark and HUID: how to check before you buy", tag="GOLD JEWELLERY", cat="Buying guide", motif="hallmark",
             desc="What the three hallmark marks on gold jewellery mean, how to verify a HUID with the BIS Care app, and what to do if a piece is below its marked purity.",
             modified=PUBLISHED, alt="How to check BIS hallmark and HUID: a 916 gold mark under a magnifying glass"),
    ]
    nv = _nov(days)
    if nv:
        nov, hi, lo = nv
        out.append(dict(
            seo_title="Why the Kerala Gold Rate Fell in November 2026", slug=SLUG_N, title=f"Why the Kerala Gold Rate Fell in November 2026: ₹{_fmt(hi[1])} to ₹{_fmt(lo[1])} per Gram in 20 Days",
            cover="Why the Kerala gold rate fell in November", tag="RATE ANALYSIS", cat="Rate analysis", motif="chart", series=nov,
            desc=f"22K gold in Kerala fell {abs((lo[1] - hi[1]) / hi[1] * 100):.1f}% from {_d(hi[0])} to {_d(lo[0])}. Daily data, the dollar price and the rupee, and what it means for buyers.",
            modified=PUBLISHED, alt="Why the Kerala gold rate fell in November 2026: falling red line, gold bars and a calendar"))
    y26 = [(k, v) for k, v in sorted(days.items()) if k[:4] == "2026"]
    if y26 and date >= PUB_Y and "2025-12-31" in days:
        out.append(dict(
            seo_title="Kerala Gold Rate 2026: Highest, Lowest, Biggest Swings", slug=SLUG_Y, title="Kerala Gold Rate in 2026: Highest, Lowest and the Biggest Swings",
            cover="Kerala gold rate in 2026", tag="RATE ANALYSIS", cat="Rate analysis", motif="chart", series=y26,
            desc=f"22K gold in Kerala peaked at ₹{pg.inr(max(v for _, v in y26))} a gram in 2026 and bottomed at ₹{pg.inr(min(v for _, v in y26))}. Month by month figures and the biggest one-day moves.",
            published=PUB_Y, modified=PUB_Y, alt="Kerala gold rate 2026 year in review: 22K high of ₹16,295 a gram on 29 January and low of ₹11,300 on 25 November, with gold bars and a houseboat"))
    if y26:
        out.append(dict(
            seo_title="Gold Rate 2027 in Kerala: What Could Move It", slug=SLUG_27, title="Gold Rate 2027 in Kerala: What Could Move It, and What 2026 Showed",
            cover="Gold rate 2027: what to watch", tag="RATE ANALYSIS", cat="Rate analysis", motif="chart", series=y26,
            desc="What could move the Kerala gold rate in 2027: world gold, the rupee, US interest rates and import duty, with our daily 2026 data. No price prediction.",
            published=PUB_27, modified=max(date, PUB_27), alt="Gold rate 2027 in Kerala: gold bars with dollar and rupee signs and a rising arrow"))
    out.append(dict(
        seo_title="Wedding Gold Budget 2027 in Kerala: 5 to 30 Pavan", slug=SLUG_W, title="Wedding Gold Budget for 2027 in Kerala: What 5 to 30 Pavan Costs, and How to Plan",
        cover="Wedding gold in 2027: plan your budget", tag="BUYING GUIDE", cat="Buying guide", motif="coins",
        desc="The full bill for 5, 10, 20 and 30 pavan with making charge and 3% GST, how many grams your budget buys, and what buying in parts did in 2026.",
        published=PUB_W, modified=max(date, PUB_W), alt="Wedding gold budget 2027 in Kerala: a bride in gold jewellery with bangles and a calculator"))
    dec = [(k, v) for k, v in sorted(days.items()) if k[:7] == "2026-12"]
    out.append(dict(
        seo_title="Bank of Japan Rate Hike: Effect on Kerala Gold Rate", slug=SLUG_J, title="Bank of Japan Raises Rates to 1.5%: What It Means for the Kerala Gold Rate",
        cover="Japan rate hike and the Kerala gold rate", tag="GOLD MARKET NEWS", cat="Market news", motif="chart" if len(dec) >= 5 else "coins", series=dec or None,
        desc="The Bank of Japan raised its rate to 1.5% on 18 December 2026. How it can reach the Kerala 22K rate, what UBS forecasts, and what buyers should check.",
        published=PUB_J, modified=date, alt="Bank of Japan rate hike and Kerala gold: the Bank of Japan building with yen and rupee signs"))
    out.append(dict(
        seo_title="Selling Old Gold in Kerala: How to Get a Fair Price", slug=SLUG_S, title="Selling Old Gold in Kerala: How to Get a Fair Price (Checklist and Worked Example)",
        cover="Selling old gold in Kerala: get a fair price", tag="BUYING AND SELLING", cat="Buying guide", motif="coins",
        desc="Before you sell or exchange old gold jewellery in Kerala: compare with the day's board rate, ask about deductions, get the test result and an itemised bill.",
        modified=date, alt="Selling old gold in Kerala: old jewellery on a weighing scale with a purchase receipt"))
    out.append(dict(
        seo_title="Making Charge on Gold Jewellery in Kerala: What Is Normal", slug=SLUG_M, title="Making Charge on Gold Jewellery in Kerala: What Is Normal and How to Compare Shops",
        cover="Making charge in Kerala: what is normal", tag="BUYING GUIDE", cat="Buying guide", motif="coins",
        desc="Making charges are quoted as a percentage or per gram. How GST applies, how to convert quotes and compare shops, with worked examples.",
        published=PUB_M, modified=date, alt="Making charges on gold jewellery in Kerala: a goldsmith working on a necklace beside a calculator"))
    if AT26 in days and ONAM26 in days:
        win = [(k, v) for k, v in sorted(days.items()) if "2026-08-14" <= k <= "2026-09-10"]
        out.append(dict(
            seo_title="Gold Rate on Onam and Akshaya Tritiya 2026 in Kerala", slug=SLUG_F, title="Kerala Gold Rate on Onam and Akshaya Tritiya 2026: What Our Daily Data Shows",
            cover="Gold rate on Onam and Akshaya Tritiya 2026", tag="RATE ANALYSIS", cat="Rate analysis", motif="chart" if len(win) >= 5 else "coins", series=win or None,
            desc=f"22K was ₹{pg.inr(days[AT26])} per gram on Akshaya Tritiya (19 Apr 2026) and ₹{pg.inr(days[ONAM26])} on Thiruvonam (26 Aug). The weeks around both, from our saved data.",
            published=PUB_F, modified=PUB_F, alt="Onam and Akshaya Tritiya gold rate 2026 in Kerala: pookalam, lamp and gold coins"))
    out.append(dict(
        seo_title="18 Carat Gold Rate in Kerala: Price per Gram and Pavan", slug=SLUG_18, title="18 Carat Gold Rate in Kerala: What You Pay and What You Get",
        cover="18 carat gold rate in Kerala", tag="BUYING GUIDE", cat="Buying guide", motif="coins",
        desc=f"18 carat gold rate in Kerala on {_d(date)}: ₹{pg.inr(rc.gram(rate, 18))} a gram. Compare with 22K, see a sample pavan bill and what to check.",
        published=PUB_18, modified=max(date, PUB_18), alt="18 carat gold rate in Kerala: two 18K rings and a 750 gold tag"))
    out.append(dict(
        seo_title="Gold Loan vs Selling Gold in Kerala: Which Is Better?", slug=SLUG_L, title="Gold Loan or Selling Gold in Kerala: Which Suits You? (RBI Rules and Examples)",
        cover="Gold loan or selling gold: which suits you", tag="BUYING AND SELLING", cat="Buying guide", motif="coins",
        desc="Gold loan vs selling gold: RBI loan-to-value limits, how lenders value your gold, return and auction rules, interest examples and questions to ask first.",
        published=PUB_L, modified=PUB_L, alt="Gold loan or selling gold in Kerala: a necklace, a loan form and a bangle held over rupee notes"))
    war = [(k, v) for k, v in sorted(days.items()) if "2026-02-20" <= k <= "2026-03-20"]
    if war:
        out.append(dict(
            seo_title="Iran Strikes and Kerala Gold Rate: What Happened Last Time", slug=SLUG_I, title="US and Israel Strike Iran Again: What Kerala Gold Did Last Time",
            cover="Iran strikes: what Kerala gold did last time", tag="GOLD MARKET NEWS", cat="Market news", motif="chart", series=war,
            desc="The US and Israel struck Iran on 2 January 2027. Our daily data shows what the Kerala 22K gold rate did when the war began on 28 February 2026.",
            published=PUB_I, modified=PUB_I, alt="Iran strikes and the Kerala gold rate, what happened in 2026: a map of Iran, gold bars, a gold bangle and a Kerala houseboat"))
    return out


# Supplied cover art keeps its own shape, so nothing gets cropped. (width, height) of each img/blog/<slug>.jpg.
COVER_SIZE = {
    "iran-strikes-kerala-gold-rate": (1200, 675),
    "kerala-gold-rate-2026-year-review": (1200, 675),
    "18-carat-gold-rate-kerala": (1012, 676), "japan-rate-hike-gold-rate-kerala-december-2026": (1012, 670),
    "hallmark-huid-gold-jewellery-kerala": (1018, 678), "gold-loan-vs-selling-gold-kerala": (1200, 675),
    "making-charge-gold-jewellery-kerala": (1018, 670), "gold-rate-2027-kerala-what-to-watch": (1018, 676),
    "why-kerala-gold-rate-fell-november-2026": (1018, 678), "gold-rate-onam-akshaya-tritiya-2026-kerala": (1018, 670),
    "selling-old-gold-kerala-fair-price": (1012, 678), "wedding-gold-budget-2027-kerala": (1200, 675),
}


COVER_VER = {"iran-strikes-kerala-gold-rate": 2}


def _size(slug):
    return COVER_SIZE.get(slug, (1200, 630))


# ---------------------------------------------------------------- page shell
def _head(base, p, kind):
    url = base + DIR + ("" if kind == "index" else p["slug"] + ".html")
    img = base + "img/blog/" + (p["slug"] if kind == "post" else "cover-blog") + ".jpg"
    title = (p.get("seo_title") or p["title"]) if kind == "post" else "Kerala Gold Rate Blog: Rate Analysis and Gold Buying Guides"
    desc = p["desc"]
    mod = p["modified"]
    iw, ih = _size(p["slug"]) if kind == "post" else (1200, 630)
    head = [
        '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{esc(title)}</title>", f'<meta name="description" content="{esc(desc)}">', f'<link rel="canonical" href="{url}">',
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">', '<meta name="theme-color" content="#0E3B2E">',
        f'<meta property="og:type" content="{"article" if kind == "post" else "website"}">', '<meta property="og:site_name" content="Kerala Gold Rate">',
        f'<meta property="og:title" content="{esc(title)}">', f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{img}">',
        f'<meta property="og:image:width" content="{iw}">', f'<meta property="og:image:height" content="{ih}">',
        '<meta property="og:locale" content="en_IN">',
    ]
    if kind == "post":
        head += [f'<meta property="article:published_time" content="{p.get("published", PUBLISHED)}">', f'<meta property="article:modified_time" content="{mod}">',
                 f'<meta property="article:section" content="{esc(p["cat"])}">', f'<meta name="author" content="{AUTHOR}">']
    head += ['<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:image" content="{img}">',
             '<link rel="icon" href="/favicon.svg" type="image/svg+xml">', '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
             '<link rel="stylesheet" href="/pages.css">', '<script src="/bg.js" defer></script>']
    return head, url, img, title


def _page(base, p, kind, nodes, crumb, main):
    head, url, img, title = _head(base, p, kind)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": p["desc"], "inLanguage": "en-IN",
         "dateModified": p["modified"], "isPartOf": {"@type": "WebSite", "url": base, "name": "Kerala Gold Rate"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Kerala Gold Rate", "item": base},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": base + DIR}] + (
            [{"@type": "ListItem", "position": 3, "name": crumb, "item": url}] if kind == "post" else [])}] + nodes}
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    head.append(f'<script type="application/ld+json">{ld_json}</script>')
    doc = ('<!doctype html>\n<html lang="en-IN">\n<head>\n' + "\n".join(head) +
           f"\n</head>\n<body>\n{mg.HEADER}\n<main class=\"page\">\n{main}\n</main>\n{mg.FOOTER}\n</body>\n</html>\n")
    return _abs(doc)


def _publisher(base):
    return {"@type": "Organization", "name": "Kerala Gold Rate", "url": base,
            "logo": {"@type": "ImageObject", "url": base + "icon-512.png", "width": 512, "height": 512}}


def _author(base):
    return {"@type": "Organization", "name": AUTHOR, "url": base + "about.html"}


def _words(main):
    return len(re.sub(r"<[^>]+>", " ", main).split())


def _post_page(base, p, lead, keys, body, faqs, sources, related, updated):
    url = base + DIR + p["slug"] + ".html"
    node, faq_html = eg._faq(faqs)
    key_html = "".join(f"<li>{k}</li>" for k in keys)
    src_html = "".join(f'<li><a href="{u}" rel="noopener">{esc(t)}</a></li>' for t, u in sources)
    rel_html = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in related)
    pub = pg.dlabel(p.get("published", PUBLISHED), "en")
    modline = f" · Updated {pg.dlabel(p['modified'], 'en')}" if p["modified"] != p.get("published", PUBLISHED) else ""
    core = f"""{body}
<h2>Questions readers ask</h2>
<div class="faq">{faq_html}</div>
{"<h2>Sources</h2><ul class='list'>" + src_html + "</ul>" if src_html else ""}
<aside class="bauthor"><p><strong>Written by the {AUTHOR}.</strong> We publish the Kerala 22K board rate every day and write from the rates we have saved (every day since 1 December 2025, and one mid-month rate for each earlier month back to January 2025), plus public sources that we link. Read more on the <a href="about.html">About page</a>. Not financial advice; rates are indicative and your jeweller's price can differ.</p></aside>
<h2>Keep reading</h2>
<ul class="list">{rel_html}</ul>"""
    mins = max(2, round(_words(lead + body + faq_html) / 210))
    main = f"""<p class="crumb"><a href="./">Home</a> › <a href="blog/">Blog</a> › {esc(p["cover"])}</p>
<h1>{esc(p["title"])}</h1>
<p class="lead">{lead}</p>
<p class="stamp">By <a href="about.html">{AUTHOR}</a> · Published {pub}{modline} · {mins} min read</p>
<figure class="bcover"><img src="img/blog/{p["slug"]}.jpg" width="{_size(p["slug"])[0]}" height="{_size(p["slug"])[1]}" alt="{esc(p["alt"])}" fetchpriority="high" decoding="async"></figure>
<div class="bkey"><strong>Key points</strong><ul>{key_html}</ul></div>
{core}"""
    post = {"@type": "BlogPosting", "@id": url + "#article", "headline": p["title"][:110], "description": p["desc"], "inLanguage": "en-IN",
            "datePublished": p.get("published", PUBLISHED), "dateModified": p["modified"], "image": [base + "img/blog/" + p["slug"] + ".jpg"],
            "author": _author(base), "publisher": _publisher(base), "mainEntityOfPage": url, "articleSection": p["cat"],
            "wordCount": _words(lead + body), "isAccessibleForFree": True}
    return _page(base, p, "post", [node, post], p["cover"], main)


# ---------------------------------------------------------------- Iran strikes, January 2027
def post_iran(base, p, days, updated):
    r = lambda v: f"₹{pg.inr(v)}"
    pre = days["2026-02-27"]
    picks = [("2026-02-27", "Day before the war"), ("2026-02-28", "War begins"), ("2026-03-01", "Highest of the jump"),
             ("2026-03-06", "Back under the old rate"), ("2026-03-20", "Three weeks in")]
    rows = [f"<tr><td>{_d(k)}</td><td>{n}</td><td>{r(days[k])}</td><td>{r(days[k] * 8)}</td></tr>" for k, n in picks]
    up, fall = days["2026-03-01"] - pre, pre - days["2026-03-20"]
    lead = (f"The US and Israel struck Iran again on the night of 1 to 2 January 2027. When the war began on 28 February 2026, "
            f"Kerala 22K gold rose {r(up)} a gram by 1 March and was back under its old rate by 6 March.")
    keys = [f"27 February 2026: {r(pre)} a gram. 1 March: {r(days['2026-03-01'])}, up {up / pre * 100:.1f}%.",
            f"20 March 2026: {r(days['2026-03-20'])}, {fall / pre * 100:.1f}% below the rate before the war.",
            "On the morning of 2 January 2027 the reported Kerala rate was ₹11,535, not yet confirmed by AKGSMA.",
            "One earlier case cannot tell us what happens this time."]
    body = f"""<h2>What happened overnight</h2>
<p>Al-Monitor and The Times of Israel report new US and Israeli strikes on Tehran and other Iranian cities, after a pause of more than eight months. Iran fired missiles at Israel. The story is still changing, so check the linked reports for the latest.</p>

<h2>Kerala gold when the war began in 2026</h2>
{eg._table(rows, ["Date", "Stage", "22K per gram", "1 pavan"], "sm")}
<p>On one pavan, the jump from 27 February to 1 March was {r(up * 8)}. Someone who bought at the top on 1 March paid {r((days['2026-03-01'] - days['2026-03-20']) * 8)} more per pavan than the 20 March rate, before making charge and GST. These figures show what the rate did. They do not show why it fell.</p>

<h2>Why this time may differ</h2>
<p>In February 2026 the rate started from {r(pre)} a gram. It now starts from about ₹11,535, and the market already knows this conflict. The first move could be up, down or small, and we do not forecast it.</p>

<h2>What to watch</h2>
<ul class="list">
<li><strong>Today.</strong> The Kerala board can revise its rate even though it is a Saturday. Check <a href="./">today's Kerala gold rate</a>.</li>
<li><strong>Monday 4 January.</strong> International gold markets are closed over the weekend, so Monday gives their first full reaction.</li>
<li><strong>The rupee.</strong> India imports its gold, so a weaker rupee raises the rupee price. Our <a href="guide-world-gold-price-to-kerala-rate.html">London to Kerala guide</a> explains the chain.</li>
</ul>
<p>If you have a wedding purchase soon, ask your jeweller about advance booking terms and read them before paying.</p>"""
    faqs = [("Will the Kerala gold rate rise because of the Iran strikes?",
             "It cannot be known. In 2026 it rose for two days and then fell below its earlier level within a week."),
            ("How much did Kerala gold rise when the war began in 2026?",
             f"From {r(pre)} a gram on 27 February to {r(days['2026-03-01'])} on 1 March, a rise of {r(up)}.")]
    sources = [("Al-Monitor: US, Israel launch new strikes against Iran (2 January 2027)", "https://www.al-monitor.com/originals/2027/01/us-israel-launch-new-strikes-against-iran-explosions-heard-nationwide"),
               ("The Times of Israel: live blog, 2 January 2027", "https://www.timesofisrael.com/liveblog-january-2-2027/"),
               ("Nasdaq: gold and silver prices spike on US-Iran war (March 2026)", "https://www.nasdaq.com/articles/gold-silver-prices-spike-us-iran-war")]
    related = [("gold-rate-history.html", "Kerala gold rate history"),
               (DIR + SLUG_27 + ".html", "Gold rate 2027 in Kerala: what could move it"),
               ("highest-gold-rate-kerala.html", "Highest gold rate in Kerala")]
    return _post_page(base, p, lead, keys, body, faqs, sources, related, updated)


# ---------------------------------------------------------------- 18 carat
def post_18k(base, p, rate, date, updated):
    k18 = rc.gram(rate, 18)
    day, src = _d(date), "the AKGSMA board rate" if rc.board18()[2] == k18 else "worked out from the 22K board rate"
    r = lambda v: f"₹{pg.inr(v)}"

    def bill(gold):
        mk = round(gold * 0.10)
        total = round((gold + mk) * 1.03)
        return mk, total - gold - mk, total

    b18, b22 = bill(k18 * 8), bill(rate * 8)
    pure18, pure22 = round(k18 / 0.75, -2), round(rate / 0.916, -2)
    pure = (f"both come to about {r(int(pure18))}" if pure18 == pure22
            else f"they come to about {r(int(pure18))} and {r(int(pure22))}")
    lead = (f"On {day}, 18 carat gold in Kerala is {r(k18)} a gram, or {r(k18 * 8)} a pavan (8 grams). This is {src}. "
            f'The rate changes, so check <a href="./">today\'s Kerala gold rate</a> before you buy.')
    keys = [f"18 carat (750) is 75% gold; 22 carat (916) is about 91.6% gold.",
            f"One pavan of 18K gold is {r(k18 * 8)} against {r(rate * 8)} for 22K, before making charge and GST.",
            "18K costs less per gram because each gram holds less gold.",
            "A hallmarked 18 carat piece is marked 18K750."]
    rows = [f"<tr><td>{n}</td><td>{r(round(k18 * w))}</td><td>{r(round(rate * w))}</td><td>{r(round((rate - k18) * w))}</td></tr>"
            for n, w in (("1 gram", 1), ("Half pavan (4 g)", 4), ("1 pavan (8 g)", 8), ("10 grams", 10))]
    bill_rows = [f"<tr><td>{n}</td><td>{r(a)}</td><td>{r(b)}</td></tr>" for n, a, b in
                 (("Gold value (8 g)", k18 * 8, rate * 8), ("Making charge, 10% assumed", b18[0], b22[0]),
                  ("GST, 3% of the total", b18[1], b22[1]), ("Total", b18[2], b22[2]))]
    body = f"""<h2>18K and 22K side by side</h2>
{eg._table(rows, ["Weight", "18K", "22K", "Difference"], "sm")}

<h2>Cheaper does not mean cheaper gold</h2>
<p>Divide each rate by its purity and, for a gram of pure gold, {pure}. You pay less for 18K because each gram holds less gold, not because the gold itself is cheaper.</p>

<h2>A sample bill for one pavan</h2>
{eg._table(bill_rows, ["Item", "18K", "22K"], "sm")}
<p>The 10% making charge is an example. Charges differ by shop and design, so ask for yours. Stones are usually priced separately: ask the jeweller to show their weight and value apart from the gold.</p>

<h2>When 18K makes sense</h2>
<p>18 carat has more alloy, so it is harder than 22 carat. It suits diamond and stone-set pieces and light daily wear. For jewellery bought mainly to hold its gold value, 22K gives more gold in each gram.</p>

<h2>What to check on the piece</h2>
<p>Look for the BIS logo, the purity mark 18K750 and the six-character HUID. Our <a href="{DIR}{SLUG_H}.html">hallmark and HUID guide</a> shows how to verify it.</p>"""
    faqs = [("What is 1 pavan of 18 carat gold today?", f"On {day}, {r(k18 * 8)} for the gold alone, before making charge and GST."),
            ("Is 18 carat the same as 750?", "Yes. 750 means 750 parts gold in 1,000."),
            ("Is 18K or 22K better?", "18K for strength and stone settings, 22K for more gold content.")]
    sources = [("AKGSMA: Kerala board rate", "https://www.akgsma.com/"),
               ("PIB / BIS: hallmarking note, November 2026 (PDF)", "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/nov/doc_10390_20261105_13595101.pdf")]
    related = [("guide-22k-916-vs-24k-vs-18k-gold-kerala.html", "22K, 916, 24K and 18K: which should you buy?"),
               (DIR + SLUG_M + ".html", "Making charge on gold jewellery in Kerala"),
               (PAVAN, "1 pavan gold rate today in Kerala")]
    return _post_page(base, p, lead, keys, body, faqs, sources, related, updated)


# ---------------------------------------------------------------- post 1: hallmark and HUID
def post_hallmark(base, p, rate, date, updated):
    lead = ("Gold jewellery sold in India is meant to carry a BIS hallmark with three marks, one of them a six-character code called the HUID. "
            "That code is what lets you check a piece yourself before you pay. This guide shows what each mark means and how to verify it.")
    keys = ["Hallmarked gold jewellery should carry three marks: the BIS logo, the purity (for example 22K916) and a 6-character HUID.",
            "Selling hallmarked gold jewellery without a HUID has not been allowed since 31 March 2023, according to the Ministry of Consumer Affairs.",
            "You can check any HUID in the BIS Care app under \"Verify HUID\" and compare it with the bill.",
            "If a hallmarked piece tests below its marked purity, BIS says the buyer can claim twice the shortfall plus the testing fee."]
    body = f"""<h2>What a hallmark is</h2>
<p>A hallmark is an official mark that certifies the proportion and fineness of the precious metal. In India it is issued by the Bureau of Indian Standards (BIS) after the piece is tested at a BIS-recognised assaying and hallmarking centre. The jeweller does not stamp it alone: the test is done by an independent centre.</p>
<p>That matters in Kerala, where most people buy 22K (916) jewellery and compare shops by making charge and design. The daily <a href="./">22K board rate</a> assumes 916 purity. The hallmark is how you confirm that the gold in your hand is what the bill says it is.</p>

<h2>The three marks, and what each tells you</h2>
<p>Under the current system, a hallmarked gold article carries three marks. Before the HUID system the article carried four (the BIS logo, the purity, the jeweller's logo and the testing centre's logo). Older four-mark pieces that you already own remain valid.</p>
{eg._table(['<tr><td><strong>BIS logo</strong></td><td>The piece was hallmarked under the BIS scheme.</td><td>Look for it with a loupe or a phone camera zoom.</td></tr>',
            '<tr><td><strong>Purity mark</strong></td><td>The carat and fineness, for example 22K916 or 18K750.</td><td>Match it to the carat on the bill.</td></tr>',
            '<tr><td><strong>HUID</strong></td><td>A 6-digit alphanumeric Hallmark Unique Identification number, different for every article.</td><td>Check it in the BIS Care app.</td></tr>'],
           ["Mark", "What it tells you", "How to check"], "sm tl")}
<p class="small">22K is 916 fineness (22 parts of 24), 18K is 750, and 14K is 585. A 24K article is nearly pure gold. The BIS standard covers 14, 18, 20, 22, 23 and 24 carat.</p>

<h2>How to verify a HUID in the BIS Care app</h2>
<ol>
<li>Install the <strong>BIS Care</strong> app (Android and iOS) from your phone's official store.</li>
<li>Open <strong>Verify HUID</strong> and type in the 6-character code stamped on the piece.</li>
<li>The app shows the details registered against that code: the jeweller and registration number, the purity, the type of article and the testing centre.</li>
<li>Compare those details with the piece and the bill. If the article type or purity does not match what you are holding, ask the jeweller to explain before you pay.</li>
</ol>

<h2>What should be on the bill</h2>
<p>BIS says the bill must describe each item, with its net gold weight, the carat and fineness and the hallmarking charge. Each piece of a pair (for example, each earring) and each separable part of an article should be hallmarked. Ask the jeweller to write the HUID on the invoice too: it makes any later check, exchange or complaint much simpler. Our <a href="guide-gold-jewellery-price-calculation-kerala.html">jewellery price guide</a> shows how the rest of the bill (making charge and 3% GST) is worked out.</p>

<h2>Checklist before you pay</h2>
<ul class="list">
<li>Find all three marks on each piece, and make sure the pair or clasp has its own.</li>
<li>Verify the HUID in BIS Care and compare the article type and purity.</li>
<li>Check that the carat and weight on the bill match the piece.</li>
<li>Compare the shop's 22K rate with the <a href="./">day's board rate</a> (today: ₹{pg.inr(rate)} per gram on {_d(date)}).</li>
<li>Keep the bill and the hallmark details together for resale or exchange.</li>
</ul>

<h2>If a piece tests below its marked purity</h2>
<p>You can have a hallmarked piece tested at any BIS-recognised assaying and hallmarking centre for a fee. BIS states that if the piece turns out to be below its marked purity, the buyer is entitled to compensation equal to twice the purity shortfall for the weight of the article, plus the testing charges (under section 49 of the BIS Rules, 2018). Keep the original bill, because the claim starts from it. The BIS consumer protection page lists the complaint routes.</p>
<p class="small">The hallmarking rules have been extended in stages and have exemptions, so check bis.gov.in for the position on the day you buy.</p>"""
    faqs = [
        ("What is HUID on gold jewellery?",
         "HUID stands for Hallmark Unique Identification. It is a 6-digit alphanumeric code that is unique to each hallmarked article and is registered with BIS."),
        ("Is hallmarking compulsory for gold jewellery in Kerala?",
         "Mandatory hallmarking applies to gold jewellery and artefacts sold by registered jewellers in notified districts, and the Ministry of Consumer Affairs states that selling hallmarked gold jewellery without a HUID has not been permitted since 31 March 2023. The rules have exemptions, so check bis.gov.in for the current position."),
        ("How do I check a HUID?",
         "Use the BIS Care app, open Verify HUID and enter the 6-character code on the piece. It shows the jeweller, registration number, purity, article type and testing centre."),
        ("Is old jewellery without a HUID still valid?",
         "The Ministry of Consumer Affairs says hallmarked jewellery that consumers already hold under the older four-mark scheme remains valid. Jewellers had a transition period to clear that older stock."),
        ("What does 916 mean on gold?",
         "916 is the fineness of 22 carat gold: 916 parts of pure gold in 1,000. It is the purity of the 22K rate shown on this site.")]
    sources = [("BIS: Hallmarking FAQ", "https://www.bis.gov.in/hallmarking-overview/hallmarking-faqs/hallmarking-faq"),
               ("BIS: Consumer protection (hallmarking)", "https://www.bis.gov.in/hallmarking-overview/consumer-protection/"),
               ("Ministry of Consumer Affairs press release on HUID, 4 March 2023 (PDF)", "https://consumeraffairs.nic.in/sites/default/files/PIB1904262.pdf")]
    related = [(DIR + SLUG_S + ".html", "Selling old gold in Kerala: how to get a fair price"),
               ("guide-22k-916-vs-24k-vs-18k-gold-kerala.html", "22K, 916, 24K and 18K gold: which to buy"),
               (HUB, "All Kerala gold buying guides")]
    return _post_page(base, p, lead, keys, body, faqs, sources, related, updated)


# ---------------------------------------------------------------- post 2: November data
def post_november(base, p, rate, date, days, g, updated):
    nov, hi, lo = _nov(days)
    gold, fx = (g or {}).get("gold") or {}, (g or {}).get("usdinr") or {}
    d_hi, d_lo, d_first, d_last = hi[0], lo[0], nov[0], nov[-1]
    drop = lo[1] - hi[1]
    pct = drop / hi[1] * 100
    gh, gl = _near(gold, d_hi), _near(gold, d_lo)
    fh, fl = _near(fx, d_hi), _near(fx, d_lo)
    has_global = all([gh, gl, fh, fl])
    ch = [(nov[i][0], nov[i][1] - nov[i - 1][1]) for i in range(1, len(nov))]
    worst = sorted(ch, key=lambda x: x[1])[:3]
    best = sorted(ch, key=lambda x: -x[1])[:2]
    lead = (f"The 22K gold rate in Kerala reached ₹{_fmt(hi[1])} per gram on {_d(d_hi)} and ₹{_fmt(lo[1])} on {_d(d_lo)}: a fall of ₹{_fmt(abs(drop))} per gram "
            f"({abs(pct):.1f}%) in 20 days, or ₹{_fmt(abs(drop) * 8)} per pavan. Here is what the daily data shows about the cause.")
    keys = [f"22K fell from ₹{_fmt(hi[1])}/g ({_d(d_hi)}) to ₹{_fmt(lo[1])}/g ({_d(d_lo)}): −₹{_fmt(abs(drop))} per gram, −{abs(pct):.1f}%.",
            f"The month began at ₹{_fmt(d_first[1])} and ended at ₹{_fmt(d_last[1])} per gram ({(d_last[1] - d_first[1]) / d_first[1] * 100:+.1f}%).".replace("-", "−"),
            f"₹{_fmt(lo[1])} is the lowest 22K rate in our daily records, which start on 1 December 2025."]
    if has_global:
        gp = (gold[gl] / gold[gh] - 1) * 100
        fp = (fx[fl] / fx[fh] - 1) * 100
        combined = ((1 + gp / 100) * (1 + fp / 100) - 1) * 100
        keys.append(f"Most of the fall came from the dollar gold price ({gp:+.1f}%). A stronger rupee ({abs(fp):.1f}%) added to it.".replace("-", "−"))
    day_rows = "".join(
        f"<tr><td>{_d(k)}</td><td>₹{_fmt(v)}</td><td>₹{_fmt(v * 8)}</td></tr>" for k, v in nov if k in
        {d_first[0], d_hi, "2026-11-12", "2026-11-18", "2026-11-20", d_lo, d_last[0]} or k == "2026-11-19")
    rows_worst = "".join(f"<li>{_d(k)}: −₹{_fmt(abs(v))} per gram (to ₹{_fmt(dict(nov)[k])})</li>" for k, v in worst)
    rows_best = "".join(f"<li>{_d(k)}: +₹{_fmt(v)} per gram (to ₹{_fmt(dict(nov)[k])})</li>" for k, v in best)
    glob_html = ""
    if has_global:
        glob_html = f"""<h2>Dollar gold price and the rupee: what moved</h2>
<p>The Kerala rate starts from the international gold price in US dollars, converted to rupees. We compare the two inputs between the same two dates, {_d(d_hi)} and {_d(d_lo)}:</p>
{eg._table([
            f'<tr><td>Kerala 22K rate (per gram)</td><td>₹{_fmt(hi[1])}</td><td>₹{_fmt(lo[1])}</td><td>{eg._pct(lo[1], hi[1])}</td></tr>',
            f'<tr><td>Gold futures (US$ per ounce)</td><td>${gold[gh]:,.1f}</td><td>${gold[gl]:,.1f}</td><td>{eg._pct(gold[gl], gold[gh])}</td></tr>',
            f'<tr><td>US dollar in rupees (USD/INR)</td><td>₹{fx[fh]:.2f}</td><td>₹{fx[fl]:.2f}</td><td>{eg._pct(fx[fl], fx[fh])}</td></tr>'],
           ["", _d(d_hi), _d(d_lo), "Change"])}
<p>Gold in dollars fell {abs(gp):.1f}%. At the same time the rupee strengthened: it took ₹{fx[fl]:.2f} instead of ₹{fx[fh]:.2f} to buy one dollar. A stronger rupee makes imported gold cheaper in rupees, so the two moves added together. Combined, they point to a fall of about {abs(combined):.1f}% in the rupee price of gold, close to the {abs(pct):.1f}% fall in the Kerala board rate. The two are not identical because the board rate also reflects local demand and the association's own call, and because the futures price we track is not the same as the spot price.</p>
<p class="small">Gold: Yahoo gold futures. USD/INR: ECB reference rate via Frankfurter. Kerala: AKGSMA board rate saved by this site. Our own saved series, not an official statistic.</p>"""
    body = f"""<h2>The month in numbers</h2>
{eg._table([day_rows], ["Date", "22K per gram", "22K per pavan"])}
<p class="small">Selected days. Every day is on the <a href="{mg.slug('2026-11')}">November 2026 daily rate page</a>.</p>

<h2>How the fall unfolded</h2>
<p>November began at ₹{_fmt(d_first[1])} per gram and rose for the first five days to the month's peak of ₹{_fmt(hi[1])} on {_d(d_hi)}. After that the rate slid, with a sharp stretch in the third week. The biggest one-day falls were:</p>
<ul>{rows_worst}</ul>
<p>The rate reached ₹{_fmt(lo[1])} on {_d(d_lo)} and then bounced. The largest daily gains in the month were:</p>
<ul>{rows_best}</ul>
<p>By 30 November the rate was ₹{_fmt(d_last[1])} per gram, which is ₹{_fmt(d_last[1] - lo[1])} above the low but ₹{_fmt(hi[1] - d_last[1])} below the peak.</p>

{glob_html}

<h2>What we cannot say from the data</h2>
<p>The data shows which inputs moved and by how much. It does not tell us why the dollar price of gold fell, and we do not guess: that depends on the global news of those weeks, which you can read in the financial press. What we can say is that this was mainly a global move that Kerala followed, and not a local pricing change.</p>

<h2>What it means if you are buying or holding</h2>
<ul class="list">
<li><strong>Buying jewellery.</strong> At the low, one pavan of 22K gold cost ₹{_fmt(lo[1] * 8)} instead of ₹{_fmt(hi[1] * 8)} at the peak. The bill also includes making charges and 3% GST, so the saving on a finished piece is a little different. See the <a href="guide-gold-jewellery-price-calculation-kerala.html">price calculation guide</a>.</li>
<li><strong>Holding gold.</strong> A fall of this size shows how far the rate can move in three weeks. Compare today's rate with your purchase rate on the <a href="gold-rate-history.html">history page</a>.</li>
<li><strong>Waiting for a lower rate.</strong> A rate that has bounced from a low can fall again or rise further, and nobody can tell which. If you must buy for a wedding or festival, our <a href="guide-festival-wedding-demand-kerala-gold-rate.html">festival and wedding demand guide</a> explains the timing risk.</li>
</ul>
<p>Today's rate is ₹{_fmt(rate)} per gram ({_d(date)}), compared with the November peak of ₹{_fmt(hi[1])}: see <a href="highest-gold-rate-kerala.html">the record highs</a>.</p>"""
    faqs = [
        ("Did the gold rate fall in Kerala in November 2026?",
         f"Yes. The 22K rate fell from ₹{_fmt(hi[1])} per gram on {_d(d_hi)} to ₹{_fmt(lo[1])} on {_d(d_lo)}, a fall of {abs(pct):.1f}%."),
        ("What was the lowest gold rate in Kerala in November 2026?",
         f"₹{_fmt(lo[1])} per gram (₹{_fmt(lo[1] * 8)} per pavan) on {_d(d_lo)}, the lowest in the daily records this site has kept since 1 December 2025."),
        ("Was the fall caused by the dollar gold price or the rupee?",
         "Mostly the dollar gold price. The rupee also strengthened during the same weeks, which added to the fall in the rupee price." if has_global else
         "The global data for these dates is not available on this page."),
        ("What was the Kerala gold rate at the end of November 2026?",
         f"₹{_fmt(d_last[1])} per gram for 22K gold on {_d(d_last[0])} (₹{_fmt(d_last[1] * 8)} per pavan).")]
    related = [(mg.slug("2026-11"), "Kerala gold rate in November 2026, day by day"),
               ("guide-world-gold-price-to-kerala-rate.html", "From London to Kerala: how the world gold price becomes your rate"),
               ("gold-rate-history.html", "Kerala gold rate history since 2025")]
    return _post_page(base, p, lead, keys, body, faqs, [], related, updated)


# ---------------------------------------------------------------- 2027: what to watch
def post_2027(base, p, rate, date, days, g, updated):
    gold, fx = (g or {}).get("gold") or {}, (g or {}).get("usdinr") or {}
    ks = [k for k in sorted(days) if k[:4] == "2026"]
    first, last = ks[0], ks[-1]
    hi = max(ks, key=lambda k: (days[k], k))
    lo = min(ks, key=lambda k: (days[k], k))
    rows = []
    for m in range(1, 13):
        mk = [k for k in ks if int(k[5:7]) == m]
        if mk:
            v = [days[k] for k in mk]
            rows.append(f'<tr><td><a href="{mg.slug(mk[0][:7])}">{pg.dlabel(mk[0], "en").split(" ", 1)[1]}</a></td><td>₹{_fmt(days[mk[0]])}</td><td>₹{_fmt(max(v))}</td><td>₹{_fmt(min(v))}</td><td>₹{_fmt(days[mk[-1]])}</td></tr>')
    pct = lambda a, b: f"{'up' if a >= b else 'down'} {abs(a - b) / b * 100:.1f}%"
    inputs = ""
    a, b = _near(gold, "2025-12-31"), _near(gold, "2026-12-31")
    fa, fb = _near(fx, "2025-12-31"), _near(fx, "2026-12-31")
    ka = _near(days, a) if a else None
    if a and b and fa and fb and ka:
        kb = _near(days, b)
        both = (gold[b] * fx[fb]) / (gold[a] * fx[fa])
        inputs = f"""<h2>World gold and the rupee against the Kerala rate</h2>
{eg._table([f"<tr><td>Gold futures, US$ per ounce</td><td>${gold[a]:,.0f}</td><td>${gold[b]:,.0f}</td><td>{pct(gold[b], gold[a])}</td></tr>",
            f"<tr><td>Rupees per US dollar</td><td>₹{fx[fa]:.2f}</td><td>₹{fx[fb]:.2f}</td><td>{pct(fx[fb], fx[fa])} (higher means a weaker rupee)</td></tr>",
            f"<tr><td>Kerala 22K per gram</td><td>₹{_fmt(days[ka])}</td><td>₹{_fmt(days[kb])}</td><td>{pct(days[kb], days[ka])}</td></tr>"],
           ["", _d(a), _d(b), "Change"])}
<p>Put the dollar price and the rupee together and gold in rupee terms is {pct(both, 1)}. The Kerala board rate is {pct(days[kb], days[ka])} over the same dates. So the two market inputs do not explain everything: import duty, the local premium and the association's own pricing also count, and our gold figures are futures saved once a day. Anyone who turns a world gold forecast straight into a Kerala price can be far off.</p>"""
    def sc(label, f):
        v = round(rate * f)
        return f"<tr><td>{label}</td><td>₹{_fmt(v * 8)}</td><td>{'+' if v >= rate else '−'}₹{_fmt(abs(v - rate) * 8)}</td></tr>"
    lead = (f"We do not forecast the 2027 rate. This page lists what moves it and the dates to check. "
            f"On {_d(date)} the 22K rate is ₹{_fmt(rate)} per gram (₹{_fmt(rate * 8)} per pavan).")
    keys = [f"In 2026 the 22K rate ranged from ₹{_fmt(days[lo])} ({_d(lo)}) to ₹{_fmt(days[hi])} ({_d(hi)}) per gram.",
            "Four things to watch in 2027: the world gold price, the rupee, US interest rates and import duty.",
            "The US Federal Reserve has eight scheduled meetings in 2027, starting 26–27 January.",
            "If you have a wedding or festival date, plan around your budget, not around a predicted price."]
    body = f"""<h2>What 2026 looked like in Kerala</h2>
<p>The year opened at ₹{_fmt(days[first])} per gram and stood at ₹{_fmt(days[last])} on {_d(last)}, {pct(days[last], days[first])}. The highest and lowest days were ₹{_fmt((days[hi] - days[lo]) * 8)} per pavan apart.</p>
{eg._table(rows, ["Month (2026)", "First", "High", "Low", "Last"])}
<p class="small">22K per gram, AKGSMA board rate as saved by this site. Each month links to its daily table.</p>
{inputs}
<h2>Four things to watch in 2027</h2>
<h3>1. World gold price</h3>
<p>Kerala's rate starts from the dollar price of gold. Central-bank buying, demand for gold funds, conflicts and worries about government debt can lift it. A strong dollar and high returns on bonds and deposits can pull it down. See <a href="guide-world-gold-price-to-kerala-rate.html">how the world price becomes the Kerala rate</a>.</p>
<h3>2. The rupee</h3>
<p>Gold is imported and priced in dollars. If the rupee weakens, Kerala pays more even when the dollar price stands still. A stronger rupee does the reverse.</p>
<h3>3. US interest rates</h3>
<p>On 9 December 2026 the Federal Reserve raised its target range by a quarter point to 4–4.25%, saying inflation remains elevated. Gold pays no interest, so higher US rates usually weigh on it, though other events can outweigh that. The 2027 meetings, as published by the Fed (dates can change):</p>
{eg._table(["<tr><td>26–27 January</td><td>27–28 July</td></tr>", "<tr><td>16–17 March</td><td>14–15 September</td></tr>", "<tr><td>27–28 April</td><td>26–27 October</td></tr>", "<tr><td>8–9 June</td><td>16–17 November</td></tr>"], ["First half", "Second half"])}
<p>Decisions are announced in the US afternoon, late at night in India, so any effect usually reaches the Kerala rate the next morning.</p>
<h3>4. Import duty and government rules</h3>
<p>A change in duty on imported gold can move the Indian price with no change in the world price. The Union Budget, usually presented on 1 February, is one time to check, but duty can also be changed on other days. Rely on <a href="https://www.indiabudget.gov.in/" rel="noopener">official Budget documents</a> and government notifications, not forwarded messages.</p>

<h2>What a move would mean for one pavan</h2>
{eg._table([sc("World gold 10% lower", 0.90), sc("World gold 5% lower", 0.95), sc("World gold 5% higher", 1.05), sc("World gold 10% higher", 1.10), sc("Rupee 5% weaker, gold unchanged", 1.05)], ["If this happened", "22K, 8 grams", "Change"])}
<p class="small">Simple arithmetic on today's rate, not a forecast. It ignores duty, local premium and rounding. Making charge and 3% GST come on top of the gold value.</p>

<h2>How to plan a purchase in 2027</h2>
<ul class="list">
<li><strong>Set the date and budget first.</strong> Then watch the <a href="./">daily Kerala rate</a> as the date gets closer.</li>
<li><strong>Consider buying in parts.</strong> It avoids putting the whole budget on one day's price.</li>
<li><strong>Read a jeweller's advance booking terms.</strong> Ask what happens if the rate falls, if you cancel, and how making charge is applied.</li>
<li><strong>Compare the full bill.</strong> Use the <a href="guide-gold-jewellery-price-calculation-kerala.html">price calculation guide</a>.</li>
</ul>"""
    faqs = [
        ("Will the gold rate go down in Kerala in 2027?", "It could move either way. It depends on the world gold price, the rupee, interest rates and duty, and none of these can be known in advance."),
        ("What was the highest gold rate in Kerala in 2026?", f"₹{_fmt(days[hi])} per gram of 22K (₹{_fmt(days[hi] * 8)} per pavan) on {_d(hi)}, in our saved data."),
        ("What was the lowest gold rate in Kerala in 2026?", f"₹{_fmt(days[lo])} per gram of 22K (₹{_fmt(days[lo] * 8)} per pavan) on {_d(lo)}, in our saved data."),
        ("Does the US Federal Reserve set the Kerala gold rate?", "No. Its decisions can move the dollar gold price and the rupee, which then feed into the Kerala rate.")]
    sources = [("Federal Reserve: FOMC statement, 9 December 2026", "https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm"),
               ("Federal Reserve: FOMC meeting calendar", "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm")]
    related = [("will-gold-rate-increase-in-kerala.html", "Will the Kerala gold rate increase?"),
               (DIR + SLUG_N + ".html", "Why the Kerala gold rate fell in November 2026"),
               ("gold-rate-history.html", "Kerala gold rate history since 2025")]
    return _post_page(base, p, lead, keys, body, faqs, sources, related, updated)


# ---------------------------------------------------------------- wedding gold budget
def _inr(v):
    n = str(int(round(v)))
    head, tail = n[:-3], n[-3:]
    head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
    return f"{head},{tail}" if head else tail


def post_wedding(base, p, rate, date, days, updated):
    def bill(grams, m, r=rate):
        return round(grams * r * (1 + m) * 1.03)
    cost = [f"<tr><td>{n} pavan</td>" + "".join(f"<td>₹{_inr(bill(n * 8, m))}</td>" for m in (0.08, 0.12, 0.18)) + "</tr>"
            for n in (1, 5, 10, 20, 30)]
    budget = [f"<tr><td>₹{_inr(b)}</td><td>{b / (rate * 1.12 * 1.03):.1f} g</td><td>{b / (rate * 1.12 * 1.03) / 8:.1f}</td></tr>" for b in (200000, 500000, 1000000, 2000000)]
    ks = [k for k in sorted(days) if k[:4] == "2026"]
    hi = max(ks, key=lambda k: (days[k], k))
    lo = min(ks, key=lambda k: (days[k], k))
    firsts = [days[min(k for k in ks if k[5:7] == m)] for m in sorted({k[5:7] for k in ks})]
    avg = round(sum(firsts) / len(firsts))
    parts = [f"<tr><td>All at once on {_d(ks[0])}</td><td>₹{_inr(days[ks[0]])}</td><td>₹{_inr(days[ks[0]] * 80)}</td></tr>",
             f"<tr><td>Equal grams each month (first saved day)</td><td>₹{_inr(avg)}</td><td>₹{_inr(avg * 80)}</td></tr>",
             f"<tr><td>All at once on the highest day, {_d(hi)}</td><td>₹{_inr(days[hi])}</td><td>₹{_inr(days[hi] * 80)}</td></tr>",
             f"<tr><td>All at once on the lowest day, {_d(lo)}</td><td>₹{_inr(days[lo])}</td><td>₹{_inr(days[lo] * 80)}</td></tr>"]
    ten = bill(80, 0.12)
    lead = (f"At the {_d(date)} rate of ₹{_inr(rate)} per gram (22K), 10 pavan of jewellery costs about ₹{_inr(ten)} with a 12% making charge and 3% GST. "
            f"The gold alone is ₹{_inr(rate * 80)}.")
    keys = [f"1 pavan is 8 grams. Its gold value today is ₹{_inr(rate * 8)}, before making charge and GST.",
            f"For 10 pavan, the gold value at 2026's highest and lowest daily rates differed by ₹{_inr((days[hi] - days[lo]) * 80)}.",
            "Making charge differs by shop and design, so ask for the percentage or per-gram figure in writing.",
            "Plan from your budget and the wedding date. Nobody knows the rate on the day you will buy."]
    body = f"""<h2>What 5 to 30 pavan costs today</h2>
{eg._table(cost, ["Weight", "8% making", "12% making", "18% making"])}
<p class="small">Full bill for 22K jewellery (1 pavan = 8 g). Bill = gold value + making charge, then 3% GST on the total. The 8%, 12% and 18% are examples, not a Kerala standard. Stones, hallmarking fees and offers are not included. Try your own figures in the <a href="making-charge-calculator-kerala.html">making charge calculator</a>.</p>

<h2>How much gold your budget buys</h2>
{eg._table(budget, ["Budget", "Weight of jewellery", "Pavan"])}
<p class="small">At today's rate with 12% making charge and 3% GST.</p>

<h2>What buying in parts did in 2026</h2>
<p>Here is the gold value of 10 pavan (80 g) under four ways of buying, using our saved 2026 rates. Making charge and GST are left out.</p>
{eg._table(parts, ["How it was bought", "Rate per gram", "10 pavan gold value"])}
<p>In 2026, buying in parts cost more than buying everything on {_d(ks[0])} and less than buying everything on the highest day. Buying in parts gives an average price. It protects you from putting everything on a high day, and it also means you miss putting everything on a low one. A year with a different price path would give a different result.</p>

<h2>Plan in five steps</h2>
<ol class="list">
<li><strong>Write down the date and the most you can spend.</strong> Keep a margin in case the rate rises.</li>
<li><strong>Count the gold you already have.</strong> If you will exchange old pieces, first read <a href="blog/selling-old-gold-kerala-fair-price.html">how to get a fair price for old gold</a>.</li>
<li><strong>List the pieces and their weights.</strong> Heavy and plain designs often carry a different making charge from light, detailed ones.</li>
<li><strong>Get written quotes from more than one shop.</strong> Compare rate per gram, making charge, stone weight and GST line by line.</li>
<li><strong>Check each piece before paying.</strong> Look for the <a href="blog/hallmark-huid-gold-jewellery-kerala.html">BIS hallmark and HUID</a> and take an itemised bill.</li>
</ol>

<h2>Questions to ask about advance booking</h2>
<ul class="list">
<li>Is the rate fixed on the day you pay, and for how long?</li>
<li>If the rate falls before delivery, do you pay the lower rate?</li>
<li>What is refunded if you cancel, and when?</li>
<li>Does the making charge offer apply to the designs you want?</li>
<li>Is everything above printed on the receipt?</li>
</ul>"""
    faqs = [
        ("How much does 10 pavan gold cost in Kerala today?", f"The gold value of 10 pavan (80 g, 22K) on {_d(date)} is ₹{_inr(rate * 80)}. With an example 12% making charge and 3% GST the bill is about ₹{_inr(ten)}."),
        ("Is it better to buy wedding gold now or later?", "No one can know that. Buying in parts, or booking with written terms, reduces the risk of paying for everything on a high day."),
        ("Is GST charged on the making charge?", "For a jewellery purchase, 3% GST applies to the total value, including the making charge."),
        ("How many grams is one pavan?", "8 grams.")]
    related = [("guide-gold-jewellery-price-calculation-kerala.html", "How a gold jewellery bill is calculated"),
               (DIR + SLUG_M + ".html", "Making charge on gold jewellery in Kerala"),
               (DIR + SLUG_27 + ".html", "Gold rate 2027: what could move it")]
    return _post_page(base, p, lead, keys, body, faqs, [], related, updated)


# ---------------------------------------------------------------- 2026 in review
def post_year(base, p, rate, date, days, updated):
    ks = [k for k in sorted(days) if k[:4] == "2026"]
    start = days["2025-12-31"]
    end = days[ks[-1]]
    hi = max(ks, key=lambda k: (days[k], k))
    lo = min(ks, key=lambda k: (days[k], k))
    moves = [(days[b] - days[a], b) for a, b in zip(["2025-12-31"] + ks, ks)]
    up = sum(1 for m, _ in moves if m > 0)
    down = sum(1 for m, _ in moves if m < 0)
    avg = round(sum(days[k] for k in ks) / len(ks))
    diff = end - start
    pct = abs(diff) * 100 / start
    way = "lower" if diff < 0 else "higher"
    fall = days[hi] - days[lo]

    def sign(v):
        return ("+" if v > 0 else "−") + "₹" + _inr(abs(v))

    names = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    months, prev = [], start
    for i, name in enumerate(names, 1):
        v = [days[k] for k in ks if int(k[5:7]) == i]
        months.append((name, v[-1], v[-1] - prev, max(v), min(v)))
        prev = v[-1]
    rows = [f"<tr><td>{n}</td><td>₹{_inr(e)}</td><td>{sign(c)}</td><td>₹{_inr(h)}</td><td>₹{_inr(l)}</td></tr>" for n, e, c, h, l in months]
    best, worst = max(months, key=lambda m: m[2]), min(months, key=lambda m: m[2])
    rises = sorted(moves, reverse=True)[:3]
    falls = sorted(moves)[:3]
    mv = lambda lst: [f"<tr><td>{_d(k)}</td><td>{sign(m)}</td><td>{sign(m * 8)}</td><td>₹{_inr(days[k])}</td></tr>" for m, k in lst]
    lead = (f"The 22K gold rate in Kerala ended 2026 at ₹{_inr(end)} a gram, ₹{_inr(abs(diff))} ({pct:.1f}%) {way} than on 31 December 2025. "
            f"In between it reached ₹{_inr(days[hi])} on {_d(hi)} and fell to ₹{_inr(days[lo])} on {_d(lo)}.")
    keys = [f"Highest: ₹{_inr(days[hi])} a gram, ₹{_inr(days[hi] * 8)} a pavan, on {_d(hi)}.",
            f"Lowest: ₹{_inr(days[lo])} a gram, ₹{_inr(days[lo] * 8)} a pavan, on {_d(lo)}.",
            f"Biggest one-day rise: {sign(rises[0][0])} a gram on {_d(rises[0][1])}. Biggest fall: {sign(falls[0][0])} on {_d(falls[0][1])}.",
            f"The rate went up on {up} days, down on {down} and stayed the same on {len(ks) - up - down}."]
    body = f"""<h2>The year month by month</h2>
{eg._table(rows, ["Month of 2026", "Month end", "Change in month", "Highest", "Lowest"])}
<p class="small">22K per gram in rupees, from one saved rate for each day. The rate is sometimes revised during a day, so a passing high or low may not appear.</p>
<p>The strongest month was {best[0]}, up ₹{_inr(best[2])} a gram. The weakest was {worst[0]}, down ₹{_inr(abs(worst[2]))}. The average of the {len(ks)} daily rates was ₹{_inr(avg)}.</p>

<h2>Biggest one-day rises</h2>
{eg._table(mv(rises), ["Date", "Change per gram", "Change per pavan", "Rate that day"])}

<h2>Biggest one-day falls</h2>
{eg._table(mv(falls), ["Date", "Change per gram", "Change per pavan", "Rate that day"])}

<h2>What the swing meant for a buyer</h2>
<p>From the high on {_d(hi)} to the low on {_d(lo)}, the rate fell ₹{_inr(fall)} a gram, or {fall * 100 / days[hi]:.1f}%. On 10 pavan (80 g) that is a difference of ₹{_inr(fall * 80)} in gold value alone, before making charge and GST. The same 10 pavan was worth ₹{_inr(days[hi] * 80)} at the high and ₹{_inr(days[lo] * 80)} at the low.</p>
<p>These figures describe what happened. They do not tell you where the rate goes in 2027. If you are buying for a wedding, see the <a href="blog/wedding-gold-budget-2027-kerala.html">2027 budget guide</a>; for daily figures, see the <a href="gold-rate-history.html">rate history</a>.</p>"""
    faqs = [
        ("What was the highest gold rate in Kerala in 2026?", f"In our daily record, 22K reached ₹{_inr(days[hi])} a gram (₹{_inr(days[hi] * 8)} a pavan) on {_d(hi)}."),
        ("What was the lowest gold rate in Kerala in 2026?", f"₹{_inr(days[lo])} a gram (₹{_inr(days[lo] * 8)} a pavan) on {_d(lo)}."),
        ("Did gold rise or fall in Kerala in 2026?", f"It ended the year {pct:.1f}% {way}: ₹{_inr(start)} a gram on 31 December 2025 and ₹{_inr(end)} on 31 December 2026.")]
    related = [("highest-gold-rate-kerala.html", "Highest gold rate in Kerala"),
               (DIR + SLUG_27 + ".html", "Gold rate 2027: what could move it"),
               (DIR + SLUG_N + ".html", "Why the rate fell in November 2026")]
    return _post_page(base, p, lead, keys, body, faqs, [("AKGSMA (All Kerala Gold and Silver Merchants Association), which announces the board rate", "https://www.akgsma.com/")], related, updated)


# ---------------------------------------------------------------- post 4: Bank of Japan rate hike
def post_japan(base, p, rate, date, days, g, updated):
    gold, fx = (g or {}).get("gold") or {}, (g or {}).get("usdinr") or {}
    ks = [k for k in sorted(days) if k <= date]
    dec = [k for k in ks if k[:7] == "2026-12"]
    d0 = dec[0] if dec else None
    last10 = ks[-10:]
    gl = _near(gold, date)
    gnow = gold.get(gl) if gl else None
    fnow = fx.get(_near(fx, date)) if fx else None
    rows = []
    for k in reversed(last10):
        gk = _near(gold, k)
        rows.append(f"<tr><td>{_d(k)}</td><td>₹{_fmt(days[k])}</td><td>₹{_fmt(days[k] * 8)}</td><td>{('$' + format(gold[gk], ',.0f')) if gk else 'n/a'}</td></tr>")
    month_line = ""
    if d0 and d0 != date:
        ch = (days[date] - days[d0]) / days[d0] * 100
        hi = max(dec, key=lambda k: (days[k], k))
        lo = min(dec, key=lambda k: (days[k], k))
        month_line = (f"This month the 22K rate has ranged from ₹{_fmt(days[lo])} on {_d(lo)} to ₹{_fmt(days[hi])} on {_d(hi)}. "
                      f"It was ₹{_fmt(days[d0])} on {_d(d0)} and ₹{_fmt(days[date])} on {_d(date)} ({mg._pct(days[date], days[d0])}).")
    def sc(label, f):
        v = round(rate * f)
        return f"<tr><td>{label}</td><td>₹{_fmt(v)}</td><td>{'+' if v >= rate else '−'}₹{_fmt(abs(v - rate))}</td></tr>"
    scen = "".join([
        sc("Gold in dollars 2% lower, rupee unchanged", 0.98), sc("Gold in dollars 2% higher, rupee unchanged", 1.02),
        sc("Rupee 1% weaker, dollar gold unchanged", 1.01), sc("Rupee 1% stronger, dollar gold unchanged", 0.99),
        sc("Gold 2% lower and rupee 1% weaker together", 0.98 * 1.01)])
    gap = ""
    if gnow:
        gap = f" Our latest saved gold futures price is ${gnow:,.0f} per ounce, so that year-end target would need a rise of about {(4250 / gnow - 1) * 100:.0f}% in under two weeks."
    lead = (f"The Bank of Japan raised its key interest rate to 1.5% from 1.25% on 18 December 2026, its third increase of the year. "
            f"Markets had expected it. For Kerala buyers the 22K rate is ₹{_fmt(rate)} per gram today (₹{_fmt(rate * 8)} per pavan). A Japanese rate decision reaches that number only indirectly, as explained below.")
    keys = ["The Bank of Japan voted 7–2 to raise its rate to 1.5%, a level last seen in 1995. The hike was widely expected before the decision.",
            "A Japanese hike affects Kerala gold only indirectly: through bond yields, the dollar and the yen, and investor mood. It does not set the Kerala rate.",
            "The Kerala rate follows two things: gold in US dollars and the dollar–rupee rate. Watch those, not one central bank.",
            "UBS cut its end-2026 gold target to $4,250 but kept $5,000 for end-2027. A forecast is not a guarantee."]
    body = f"""<h2>What the Bank of Japan decided</h2>
<p>On 18 December 2026 the Bank of Japan raised its policy rate by a quarter point to 1.5%. The vote was 7–2: two board members wanted to wait and study the effect of earlier increases. It was the third hike of 2026. The bank signalled more increases and warned that underlying inflation could climb above its 2% target. Economists polled by Reuters expect 1.75% by March, according to one report. Ahead of the meeting the yen traded near 161.6 per dollar.</p>
<p>The hike was priced in before it happened. When a decision is this widely expected, the market reaction on the day is often smaller than the headline suggests, and the bigger moves come from the governor's comments about the next step.</p>

<h2>How a Japanese rate hike can reach gold</h2>
<p>Gold pays no interest, so it competes with bonds and deposits for investors' money. A Japanese hike can touch gold through three routes:</p>
<ul class="list">
<li><strong>Bond yields.</strong> Higher Japanese yields can pull money towards interest-paying assets, which is a mild negative for gold.</li>
<li><strong>The yen and the dollar.</strong> Gold is priced in US dollars. A stronger yen tends to weaken the dollar, which usually helps gold. If the dollar firms up against other currencies instead, gold can come under pressure. What happens depends on what other central banks do at the same time.</li>
<li><strong>Investor mood.</strong> Rate changes shift positions in bonds, shares and currencies. If a hike raises worries about growth or markets, gold can gain as a safe haven instead.</li>
</ul>
<p>The effects can offset each other, so one rate decision rarely decides the gold price on its own.</p>

<h2>How the Kerala 22K rate is built</h2>
<p>The Kerala board rate follows the international gold price in dollars, converted into rupees. So two inputs matter most: <a href="guide-world-gold-price-to-kerala-rate.html">the dollar gold price and the USD/INR rate</a>. Local demand, duty and the association's own judgement add to that. A quick feel for the sizes involved, at today's rate of ₹{_fmt(rate)} per gram:</p>
{eg._table([scen], ["If this happens", "Approximate 22K per gram", "Change"])}
<p class="small">Illustration only: it multiplies today's rate by the percentage change and ignores local premiums and the association's rounding. It is not a forecast.</p>
{f'<p>On our saved series, gold futures were ${gnow:,.0f} per ounce and USD/INR about ₹{fnow:.2f} on {_d(gl)}.</p>' if gnow and fnow else ''}

<h2>The Kerala rate over the last ten days</h2>
{eg._table(rows, ["Date", "22K per gram", "22K per pavan", "Gold futures (US$/oz)"])}
<p class="small">Kerala: AKGSMA board rate saved by this site. Gold: Yahoo gold futures, saved once a day, so it can differ from the spot price. Every day is on the <a href="{mg.slug('2026-12')}">December 2026 daily rate page</a>.</p>
<p>{month_line}</p>

<h2>What forecasters say</h2>
<p>In its December revision UBS lowered its end-2026 gold target from $4,500 to $4,250 per ounce and its 2027 average from $4,800 to $4,600, but kept $5,000 for the end of 2027, citing central-bank buying, debt worries and geopolitics against the drag of higher real rates and a firm dollar.{gap} Different banks publish different numbers, and forecasts have been revised several times this year. Treat them as scenarios.</p>

<h2>Will a Japanese rate hike crash gold?</h2>
<p>Nothing in one hike makes a crash certain. Things that can weigh on gold are higher US real interest rates, a stronger dollar, falling demand for gold funds and money moving into interest-bearing assets. Things that can support it are central-bank buying, geopolitical risk, government-debt worries and strong physical demand in big markets. Kerala prices also move with the rupee: if the rupee weakens while dollar gold falls, part of the fall disappears in Kerala.</p>

<h2>What to check before you buy</h2>
<ul class="list">
<li><strong>Use the board rate, not the headline.</strong> Compare the jeweller's quote with today's <a href="./">Kerala 22K rate</a>.</li>
<li><strong>Remember the bill.</strong> The final price adds making charges and 3% GST on top of the gold value. Our <a href="guide-gold-jewellery-price-calculation-kerala.html">price calculation guide</a> shows the working.</li>
<li><strong>Do not time a purchase on one event.</strong> If you need gold for a wedding or festival, fix your date and budget first. See the <a href="will-gold-rate-increase-in-kerala.html">view on whether the rate will rise</a>, built from our own indicators.</li>
</ul>"""
    faqs = [
        ("What did the Bank of Japan decide on 18 December 2026?",
         "It raised its policy rate by 0.25 percentage points to 1.5% from 1.25%, by a 7–2 vote. It was its third increase of 2026."),
        ("Does the Bank of Japan decide the Kerala gold rate?",
         "No. The Kerala rate follows the dollar gold price and the dollar–rupee rate, plus local factors. A Japanese hike can move gold only through bond yields, currencies and investor sentiment."),
        ("Will gold become cheaper in Kerala after the Japan rate hike?",
         "It is not certain. The hike was widely expected, and the effect on dollar gold can go either way. The rupee also matters: a weaker rupee keeps Kerala prices higher."),
        ("What is UBS's gold forecast?",
         "In December 2026 UBS set a year-end 2026 target of $4,250 per ounce, a 2027 average of $4,600 and kept $5,000 for the end of 2027. Forecasts are estimates, not promises."),
        ("What is the Kerala 22K gold rate today?",
         f"₹{_fmt(rate)} per gram and ₹{_fmt(rate * 8)} per pavan on {_d(date)}, the AKGSMA board rate.")]
    sources = [("Bank of Japan signals more rate hikes after 7–2 vote (investingLive, 18 Dec 2026)", "https://investinglive.com/central-banks/bank-of-japan-signals-more-rate-hikes-after-7-2-vote-how-soon-is-the-next-one-alt-headlines"),
               ("Bank of Japan raises benchmark rate to 1.5%, third hike of 2026 (PiQ Markets)", "https://piqmarkets.com/story/bank-of-japan-raises-benchmark-rate-to-1-5-third-hike-of-2026"),
               ("Economic calendar in Asia, 18 December 2026: BoJ hike expected (investingLive)", "https://investinglive.com/central-banks/economic-calendar-in-asia-december-18-2026-bank-of-japan-rate-hike-expected"),
               ("BOJ set to hike rates to 31-year high of 1.5% (Archyde, citing a Reuters poll)", "https://www.archyde.com/boj-set-to-hike-rates-to-31-year-high-of-1-5-markets-focus-on-uedas-tightening-signals/"),
               ("Gold's 'disappointing year' prompts UBS to cut year-end price forecast to $4,250/oz (Kitco, 1 Dec 2026)", "https://www.kitco.com/news/article/2026-12-01/golds-disappointing-year-prompts-ubs-cut-year-end-price-forecast-4250oz")]
    related = [("guide-world-gold-price-to-kerala-rate.html", "From London to Kerala: how the world gold price becomes your rate"),
               (DIR + SLUG_N + ".html", "Why the Kerala gold rate fell in November 2026"),
               ("will-gold-rate-increase-in-kerala.html", "Will the Kerala gold rate increase?"),
               ("gold-rate-history.html", "Kerala gold rate history since 2025")]
    return _post_page(base, p, lead, keys, body, faqs, sources, related, updated)


# ---------------------------------------------------------------- post 3: selling old gold
def post_selling(base, p, rate, date, updated):
    g20 = 20
    val = rate * g20
    lead = ("Selling or exchanging old gold is where small differences in terms turn into thousands of rupees. "
            "Most of that difference sits in a few questions you can ask before you hand over the jewellery. This checklist covers them, with a worked example at today's rate.")
    keys = ["Find out the day's 22K board rate first, then ask the shop for its buying rate and every deduction in writing.",
            "Get the gold tested and weighed in front of you, and ask for the test result and weight on the bill.",
            "Compare cash against exchange in rupees, not percentages: making charges and GST on the new piece still apply.",
            "Take offers from at least two shops. You are not obliged to sell where you bought."]
    ex_rows = []
    for ded in (0, 2, 4, 6):
        payout = round(val * (1 - ded / 100))
        ex_rows.append(f"<tr><td>{ded}%</td><td>₹{pg.inr(payout)}</td><td>₹{pg.inr(val - payout)}</td></tr>")
    body = f"""<h2>1. Know what you are selling</h2>
<p>Write down the weight, the carat (22K or 916 for most Kerala jewellery) and whether the piece has stones, enamel or a lac filling. Stones and filling are not gold, so they are weighed out or deducted. If the piece is hallmarked, note the marks: our <a href="{DIR}{SLUG_H}.html">hallmark and HUID guide</a> shows what to look for.</p>

<h2>2. Know the day's rate</h2>
<p>The board rate for 22K gold on {_d(date)} is ₹{pg.inr(rate)} per gram (₹{pg.inr(rate * 8)} per pavan). That is the reference for gold of 916 purity. A shop buying old gold usually pays less than the board rate for the same gold, because it takes a margin and may deduct for melting loss or impurity. The size of that gap is what you are comparing. Check the live rate on the <a href="./">home page</a> on the morning you sell, because it changes daily.</p>

<h2>3. Ask these questions before you agree</h2>
<ul class="list">
<li>What buying rate will you pay per gram for 22K gold today, and how do you decide it?</li>
<li>How will you test the purity (touchstone, XRF machine, or melting), and can I watch?</li>
<li>Are you deducting anything for wastage, impurity, stones or melting? How much, and why?</li>
<li>Will the bill show the weight, the purity result, the rate and each deduction?</li>
<li>How will I be paid (bank transfer, cheque or cash)?</li>
</ul>

<h2>A worked example at today's rate</h2>
<p>Suppose you sell {g20} grams of plain 22K jewellery. At the board rate of ₹{pg.inr(rate)} per gram the gold is worth ₹{pg.inr(val)}. The table shows what you would receive if the shop deducts different percentages. The deductions are examples to show the arithmetic. They are not typical or quoted terms: shops differ, so ask for yours.</p>
{eg._table(ex_rows, ["Deduction", "You receive", "Difference from board rate"], "sm")}
<p>The point of the table is to turn "a small deduction" into rupees. A shop that offers a higher buying rate but deducts more can pay you less than one with a lower rate and no deduction.</p>

<h2>Cash or exchange?</h2>
<ul class="list">
<li><strong>Cash.</strong> You are paid for the gold content at the shop's buying rate. Making charges paid when you first bought the piece are normally not returned, because the shop is valuing the gold, not the design.</li>
<li><strong>Exchange.</strong> The value of the old gold is set off against the new piece. Making charges and GST on the new piece still apply, so compare the final bill with what you would pay if you sold for cash and bought separately.</li>
</ul>

<h2>Paperwork and payment</h2>
<p>Ask for an itemised bill or receipt that shows the weight before and after testing, the purity result, the rate and deductions, the amount paid and how. For larger amounts ask for a bank transfer instead of cash, and keep the receipt together with your original purchase bill. If you are selling at a profit, there may be tax to consider: ask a tax adviser, because the rules depend on how long you held the gold and can change.</p>

<h2>Common mistakes to avoid</h2>
<ul class="list">
<li>Selling to the first shop without comparing at least one more offer.</li>
<li>Agreeing to "adjustments" without a written percentage.</li>
<li>Letting the piece leave your sight during testing or melting.</li>
<li>Comparing buying rates without comparing the deductions.</li>
</ul>"""
    faqs = [
        ("Do jewellers pay the board rate when buying old gold?",
         "Not usually. The board rate is the reference for 22K gold. A shop buying old gold normally pays a lower rate or deducts for impurity or melting loss, so ask for the exact buying rate and every deduction in writing."),
        ("Do I get the making charge back when I sell old jewellery?",
         "Generally no. Shops value old jewellery by its gold content, not its design, so the making charge you paid on purchase is normally not returned."),
        ("Do I have to sell the gold to the shop I bought it from?",
         "No. You can sell to any buyer. Comparing offers from at least two shops is the simplest way to check you are getting a fair price."),
        ("Is exchange better than selling for cash?",
         "It depends on the terms. Compare the final bill for the exchange with the cash you would receive plus the cost of buying the new piece separately.")]
    related = [(DIR + SLUG_L + ".html", "Gold loan or selling gold: which suits you"),
               (DIR + SLUG_H + ".html", "BIS hallmark and HUID: how to check before you buy"),
               ("guide-gold-jewellery-price-calculation-kerala.html", "How to calculate gold jewellery price in Kerala"),
               (PAVAN, "1 pavan gold rate today in Kerala")]
    return _post_page(base, p, lead, keys, body, faqs, [], related, updated)


# ---------------------------------------------------------------- gold loan vs selling
def post_loan(base, p, rate, date, updated):
    lead = ("Need money and have gold at home? A gold loan lets you get the jewellery back if you repay. Selling ends the matter, with no interest to pay. "
            "Which is better depends mostly on whether you can repay, and on time.")
    keys = ["Choose a loan only if you want the same jewellery back and know where the repayment will come from.",
            "RBI caps a consumption loan at 85%, 80% or 75% of the gold's value, depending on the amount borrowed.",
            "A lender values your gold by its own RBI rule, not at the Kerala board rate of the day.",
            "Compare the total interest and fees with what you would lose by selling and buying again later."]
    ltv = [f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in (("Up to ₹2.5 lakh", "85%"), ("Above ₹2.5 lakh, up to ₹5 lakh", "80%"), ("Above ₹5 lakh", "75%"))]
    ints = [f"<tr><td>{r}%</td><td>₹{pg.inr(1000 * r)}</td><td>₹{pg.inr(100000 + 1000 * r)}</td></tr>" for r in (9, 12, 18)]
    body = f"""<h2>The short answer</h2>
<ul class="list">
<li><strong>A loan may suit you</strong> if the need is short, the jewellery matters to your family and you have a clear source of repayment.</li>
<li><strong>Selling may suit you</strong> if you do not expect to repay, or you no longer want the piece. See our <a href="{DIR}{SLUG_S}.html">checklist for selling old gold</a>.</li>
</ul>

<h2>How much can you borrow?</h2>
<p>The Reserve Bank of India limits the loan-to-value (LTV) ratio: the loan outstanding as a share of the value of the pledged gold. For consumption loans the ceiling per borrower is:</p>
{eg._table(ltv, ["Total loan", "Maximum LTV"], "sm")}
<p>These are ceilings. A lender can offer less. Lenders had to follow these rules by 1 April 2026 at the latest; a loan sanctioned before the lender adopted them stays under the earlier rules.</p>

<h2>How the lender values your gold</h2>
<p>Only the gold content counts, not stones or gems. The price used is the lower of the average closing price of the last 30 days and the previous day's closing price for that purity, as published by IBJA or a SEBI-regulated commodity exchange. So the value on your loan can differ from the Kerala board rate, which is ₹{pg.inr(rate)} per gram of 22K on {_d(date)}.</p>
<p><strong>Example of the limit:</strong> if the lender values your gold at ₹2,00,000, the most it can lend is ₹1,70,000 (85%). If it values the gold at ₹8,00,000, the ceiling is ₹6,00,000 (75%).</p>

<h2>What a loan costs</h2>
<p>Here is simple interest on ₹1,00,000 for one year. The rates are examples only, not any lender's offer. Ask each lender for its yearly rate, how interest is added and every fee.</p>
{eg._table(ints, ["Yearly rate", "Interest for a year", "Total to repay"], "sm")}
<p>A bullet loan, where you pay everything at the end, can run for at most 12 months before it must be renewed. For these loans the LTV limit applies to the total due at the end, including interest, so the cash you get at the start is lower.</p>

<h2>Your protections</h2>
<ul class="list">
<li><strong>Return of gold:</strong> the same day you repay in full where possible, and within seven working days at the latest. If the lender is at fault for a later return, it owes ₹5,000 for each day of delay.</li>
<li><strong>Before an auction:</strong> the lender must give you adequate notice to repay.</li>
<li><strong>Auction price:</strong> the reserve price is at least 90% of current value (85% after two failed auctions).</li>
<li><strong>Surplus:</strong> money left after your dues must be refunded within seven working days of the lender receiving the full auction proceeds.</li>
<li><strong>Weight limits:</strong> per borrower, up to 1 kg of gold ornaments and 50 g of gold coins can be pledged.</li>
</ul>

<h2>Ask before you sign</h2>
<ul class="list">
<li>What weight, purity and value have you recorded for each piece?</li>
<li>What is the yearly interest rate, and what fees apply?</li>
<li>What happens if the gold price falls and the loan goes over the limit?</li>
<li>Can I repay early, and is there a charge?</li>
<li>Will I get a written statement of the terms and the auction process?</li>
</ul>

<h2>Check the lender</h2>
<p>Borrow from a bank, co-operative bank or finance company that RBI regulates, and keep the receipt that lists your pieces. Informal lenders may not follow these protections.</p>"""
    faqs = [
        ("How much gold loan can I get against my gold in India?",
         "For consumption loans the ceiling is 85% of the gold's value up to ₹2.5 lakh, 80% above ₹2.5 lakh up to ₹5 lakh, and 75% above ₹5 lakh. A lender may offer less."),
        ("Is a gold loan calculated at today's Kerala gold rate?",
         "No. The lender uses the lower of the 30-day average and the previous day's closing price for that purity, from IBJA or a SEBI-regulated exchange, and counts only the gold content."),
        ("How soon must the lender return my gold after I repay?",
         "The same day where possible, and no later than seven working days. A delay caused by the lender carries compensation of ₹5,000 a day."),
        ("Is it better to sell gold or take a gold loan?",
         "A loan is usually the choice if you want the jewellery back and can repay. If you cannot repay, selling avoids interest and the risk of auction.")]
    sources = [("Reserve Bank of India: Lending Against Gold and Silver Collateral Directions, 2025", "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12859")]
    related = [(DIR + SLUG_S + ".html", "Selling old gold in Kerala: how to get a fair price"),
               (DIR + SLUG_H + ".html", "BIS hallmark and HUID: how to check before you buy"),
               (PAVAN, "1 pavan gold rate today in Kerala")]
    return _post_page(base, p, lead, keys, body, faqs, sources, related, updated)


def post_making(base, p, rate, date, updated):
    g = 8
    gold = rate * g
    def total(mk_pct, wast_pct=0.0):
        mk = gold * mk_pct / 100
        wa = gold * wast_pct / 100
        sub = gold + mk + wa
        return mk, wa, sub, sub * 0.03, sub * 1.03
    lead = (f"The gold rate is the same in every Kerala shop on a given day, so the making charge is where bills for the same weight start to differ. "
            f"This guide explains how making charges are quoted, what range is reported across India, how GST applies, and how to compare two quotes in rupees. "
            f"The worked examples use today's 22K board rate of ₹{pg.inr(rate)} per gram.")
    keys = ["There is no fixed or regulated making charge. Published guides report a very wide range, roughly 3% to 25% of the gold value, depending on whether the piece is machine-made or hand-finished.",
            "Shops quote it as a percentage of the gold value or as a flat amount per gram. Convert both to rupees for your weight before you compare.",
            "On GST, the official CBIC (GST Council) FAQ says 3% applies to the total transaction value of jewellery, whether or not the making charge is shown separately.",
            "Ask whether wastage is billed separately, and whether the making charge is on the gold value before or after wastage."]
    pct_rows = []
    for pc in (5, 8, 10, 12, 15, 20):
        mk, wa, sub, gs, tot = total(pc)
        pct_rows.append(f"<tr><td>{pc}%</td><td>₹{pg.inr(round(mk))}</td><td>₹{pg.inr(round(gs))}</td><td>₹{pg.inr(round(tot))}</td></tr>")
    flat_rows = []
    for fl in (400, 600, 800, 1000, 1200):
        flat_rows.append(f"<tr><td>₹{pg.inr(fl)} per gram</td><td>{fl / rate * 100:.1f}%</td><td>₹{pg.inr(fl * g)}</td></tr>")
    # comparison: three quotes for the same 8 g piece
    qa = total(10)
    qb = total(8, 3)
    mk_c = 900 * g
    sub_c = gold + mk_c
    qc = (mk_c, 0, sub_c, sub_c * 0.03, sub_c * 1.03)
    cmp_rows = ""
    for name, q, note in (("Shop A: 10% making charge", qa, "no wastage"),
                          ("Shop B: 8% making charge + 3% wastage", qb, "wastage billed separately"),
                          ("Shop C: ₹900 per gram flat", qc, "flat rate")):
        cmp_rows += f"<tr><td>{name}</td><td>₹{pg.inr(round(q[0] + q[1]))}</td><td>₹{pg.inr(round(q[3]))}</td><td>₹{pg.inr(round(q[4]))}</td></tr>"
    body = f"""<h2>What a making charge is</h2>
<p>The board rate is the price of the gold alone. A finished piece also carries the cost of turning that gold into jewellery: design, labour, finishing and the jeweller's margin. That is the making charge. Our <a href="guide-gold-jewellery-price-calculation-kerala.html">price calculation guide</a> shows where it sits in the bill.</p>

<h2>Two ways shops quote it</h2>
<ul class="list">
<li><strong>A percentage of the gold value.</strong> Common for jewellery. A 10% making charge on ₹{pg.inr(gold)} of gold is ₹{pg.inr(round(gold * 0.10))}. It rises and falls with the gold rate.</li>
<li><strong>A flat amount per gram.</strong> Common for coins, bars and some chains. It does not move with the daily rate.</li>
</ul>
<p>Some jewellers also bill wastage, meaning gold lost in making, as a separate percentage. One retailer's buying guide advises asking for that percentage and says that for standard jewellery anything significantly above 5% deserves a closer look. Treat that as one seller's rule of thumb, not an industry standard.</p>

<h2>What is "normal"?</h2>
<p>Nobody sets one. Consumer-finance guides report that India-wide making charges range from about 3% to 25% of the gold value, and that intricate hand-finished work sits at the top of that range. We do not publish Kerala shop-level making charges, so we will not claim one number as the Kerala norm. What you can do is compare like with like: the same weight, the same purity and a similar design from at least two shops.</p>

<h2>The same 8 g piece at different making charges</h2>
<p>One pavan is 8 grams. At the board rate of ₹{pg.inr(rate)} per gram on {_d(date)}, the gold alone is ₹{pg.inr(gold)}. The table adds a making charge and then 3% GST on the total. The percentages are examples for the arithmetic, not quoted shop terms.</p>
{eg._table(pct_rows, ["Making charge", "Making charge in rupees", "GST at 3%", "Bill for 8 g"], "sm")}

<h2>Convert a per-gram quote into a percentage</h2>
<p>If a shop quotes a flat amount per gram, divide it by the day's rate. At ₹{pg.inr(rate)} per gram:</p>
{eg._table(flat_rows, ["Flat quote", "Same as this percentage", "Making charge for 8 g"], "sm")}
<p>Because the percentage version moves with the gold rate and the flat version does not, a flat quote gets relatively cheaper on days when the rate rises and dearer when it falls.</p>

<h2>How GST is applied</h2>
<p>You will see two versions online: 3% on the gold plus 5% on the making charge, or 3% on the whole bill. The GST Council's published FAQ for gems and jewellery answers this directly. Asked whether to charge 3% on the total value or 3% on gold and 5% on making charges, it says GST is payable at 3% of the total transaction value of jewellery, whether the making charge is shown separately or not. The 5% rate in the same FAQ is for a registered job worker's charges to the jeweller, not for the customer's bill. Rules can change, so check the GST line on your own invoice. Our calculators use 3% on the gold and making charge together.</p>

<h2>Compare three quotes in rupees</h2>
<p>Same 8 g piece, same day, three ways of quoting. The terms are made up to show the method.</p>
{eg._table(cmp_rows, ["Quote", "Making + wastage", "GST at 3%", "Bill for 8 g"], "sm")}
<p>Shop B has the lowest headline percentage, but its separate wastage makes its bill higher than Shop A's. Shop C's flat quote works out cheapest here, equal to {900 / rate * 100:.1f}% of the gold value at today's rate. Comparing only the first percentage you hear can mislead you. The bill total for the same weight is the figure that counts. To test your own quotes, use the <a href="making-charge-calculator-kerala.html">making charge calculator</a>.</p>

<h2>Checklist before you pay</h2>
<ul class="list">
<li>Ask for the making charge as a percentage and in rupees for your piece.</li>
<li>Ask whether wastage is separate, and what it is charged on.</li>
<li>Check the weight, the rate used and that it matches the board rate for that day on our <a href="./">home page</a>.</li>
<li>Look for the hallmark: see our <a href="{DIR}{SLUG_H}.html">BIS hallmark and HUID guide</a>.</li>
<li>Ask for an itemised bill with gold value, making charge, any stone cost, GST and hallmarking fee shown separately.</li>
<li>Remember that making charges are generally not returned when you sell. Read <a href="{DIR}{SLUG_S}.html">selling old gold in Kerala</a>.</li>
</ul>"""
    faqs = [
        ("What is a normal making charge for gold jewellery in Kerala?",
         "There is no regulated figure. Guides report India-wide making charges from about 3% to 25% of the gold value, with plain machine-made pieces at the lower end and intricate hand-finished work at the higher end. Compare two or three shops for the same weight and design."),
        ("Is GST charged on making charges?",
         "Yes, as part of the jewellery's value. The GST Council's FAQ says 3% GST applies to the total transaction value of jewellery, whether the making charge is shown separately or not. The separate 5% rate is for job work between a registered job worker and the jeweller."),
        ("Is the making charge the same as wastage?",
         "Not always. Some shops include wastage in the making charge, and some bill it as a separate percentage. Ask which it is and what it is charged on."),
        ("Can I negotiate the making charge?",
         "Many buyers do, because the gold rate is the same in every shop and the making charge is where shops differ. Ask for it in rupees for your piece and compare with another shop's quote."),
        ("Do I get the making charge back when I sell the gold?",
         "Generally no. Shops buying old jewellery value it by gold content, so the making charge you paid is normally not returned.")]
    sources = [
        ("GST Council: FAQ on Gems and Jewellery (sectoral series)", "https://gstcouncil.gov.in/sites/default/files/2024-02/sectoral-fq-gems-jewellery.pdf"),
        ("BlueStone: GST on gold jewellery 2026 (cites the CBIC FAQ)", "https://blog.bluestone.com/gst-on-gold-jewellery-2026/"),
        ("BankBazaar: wastage and making charges of gold jewellery", "https://www.bankbazaar.com/gold-rate/making-and-wastage-charges-gold-jewellery.html"),
        ("Aditya Birla Capital: what are making charges on gold", "https://www.adityabirlacapital.com/abc-of-money/gold-making-charges")]
    related = [("guide-gold-jewellery-price-calculation-kerala.html", "How to calculate gold jewellery price in Kerala"),
               (DIR + SLUG_S + ".html", "Selling old gold in Kerala: how to get a fair price"),
               (DIR + SLUG_H + ".html", "BIS hallmark and HUID: how to check before you buy"),
               (PAVAN, "1 pavan gold rate today in Kerala")]
    return _post_page(base, p, lead, keys, body, faqs, sources, related, updated)


def _around(days, day, offsets):
    import datetime as _dt
    t = _dt.date.fromisoformat(day)
    ref = days[day]
    rows = []
    for off in offsets:
        k = (t + _dt.timedelta(days=off)).isoformat()
        v = days.get(k)
        if v is None:
            continue
        label = "Festival day" if off == 0 else (f"{abs(off)} days before" if off < 0 else f"{off} days after")
        chg = "" if off == 0 else f"{(v - ref) / ref * 100:+.1f}%".replace("-", "−")
        b1, b2 = ("<strong>", "</strong>") if off == 0 else ("", "")
        rows.append(f"<tr><td>{b1}{label}{b2}</td><td>{b1}{_d(k)}{b2}</td><td>{b1}₹{pg.inr(v)}{b2}</td><td>{b1}₹{pg.inr(v * 8)}{b2}</td><td>{chg or '–'}</td></tr>")
    return rows


def post_festivals(base, p, rate, date, days, g, updated):
    at, on = days[AT26], days[ONAM26]
    offs = (-14, -7, -3, 0, 3, 7, 14)
    def stats(day):
        import datetime as _dt
        t = _dt.date.fromisoformat(day)
        win = [(k, v) for k, v in sorted(days.items()) if abs((_dt.date.fromisoformat(k) - t).days) <= 14]
        hi = min(win, key=lambda x: (-x[1], x[0]))
        lo = min(win, key=lambda x: (x[1], x[0]))
        return hi, lo
    at_hi, at_lo = stats(AT26)
    on_hi, on_lo = stats(ONAM26)
    y26 = [v for k, v in days.items() if k[:4] == "2026"]
    lead = (f"Many families in Kerala plan gold purchases around Akshaya Tritiya and Onam. We have saved the daily 22K board rate since 1 December 2025, "
            f"so we can show what the rate actually did around both days in 2026. On Akshaya Tritiya (19 April) it was ₹{pg.inr(at)} per gram. On Thiruvonam (26 August) it was ₹{pg.inr(on)}.")
    keys = [f"Akshaya Tritiya, 19 April 2026: ₹{pg.inr(at)} per gram (₹{pg.inr(at * 8)} per pavan). The highest rate in the 14 days either side was ₹{pg.inr(at_hi[1])} on {_d(at_hi[0])}; the lowest was ₹{pg.inr(at_lo[1])} on {_d(at_lo[0])}.",
            f"Thiruvonam, 26 August 2026: ₹{pg.inr(on)} per gram (₹{pg.inr(on * 8)} per pavan). In the 14 days either side the high was ₹{pg.inr(on_hi[1])} on {_d(on_hi[0])} and the low ₹{pg.inr(on_lo[1])} on {_d(on_lo[0])}.",
            "In both cases the rate on the festival day was at or close to the local high. We have only one year of daily records, so this is what happened in 2026, not a rule.",
            "Our records before December 2025 are not daily, so we do not compare with the 2025 festivals."]
    body = f"""<h2>The dates</h2>
<p>Akshaya Tritiya fell on Sunday, 19 April 2026. Thiruvonam, the main day of Onam, fell on Wednesday, 26 August 2026. The dates follow the lunar and Malayalam calendars, so they move each year in the English calendar. Our daily records start on 1 December 2025, and 2026 is the only year with a full set of days for both festivals.</p>

<h2>Akshaya Tritiya 2026: the rate in the weeks around it</h2>
<p>The table shows the 22K board rate on the festival day and on the days around it. The percentage is the change from the festival-day rate.</p>
{eg._table(_around(days, AT26, offs), ["When", "Date", "22K per gram", "22K per pavan", "Change vs festival day"], "sm")}
<p>The rate rose through the first half of April, reached ₹{pg.inr(at_hi[1])} on {_d(at_hi[0])}, was ₹{pg.inr(at)} on the festival day, and was lower two weeks later.</p>

<h2>Onam 2026: the rate in the weeks around Thiruvonam</h2>
{eg._table(_around(days, ONAM26, offs), ["When", "Date", "22K per gram", "22K per pavan", "Change vs festival day"], "sm")}
<p>The rate jumped between 19 and 24 August, held near ₹{pg.inr(on)} for the festival days, and then fell by ₹{pg.inr(on - on_lo[1])} per gram to ₹{pg.inr(on_lo[1])} on {_d(on_lo[0])}.</p>

<h2>What this does and does not show</h2>
<ul class="list">
<li><strong>It is one year.</strong> Two festival days in one year cannot show a pattern. The rate was near a local high on both days in 2026; in another year it could be near a low.</li>
<li><strong>The rate follows the world market.</strong> As our <a href="{G6}">festival and wedding demand guide</a> explains, the Kerala rate starts from the international gold price and the rupee. Festival buying is one possible influence on shop prices, but we cannot separate it from the rest in this data.</li>
<li><strong>The rate is not the bill.</strong> On any day, the bill adds a making charge and 3% GST. See our <a href="{DIR}{SLUG_M}.html">making charge guide</a> to compare shops.</li>
</ul>

<h2>If you plan to buy for a festival</h2>
<ul class="list">
<li>Decide the weight and budget first, then check the day's rate on the <a href="./">home page</a>.</li>
<li>Remember that the rate is the same in every shop on a given day. Compare the making charge and the final bill.</li>
<li>Look at the recent trend on the <a href="gold-rate-history.html">rate history page</a> before the festival week, not only on the day.</li>
<li>If you are tempted by a buying-hour or festival offer, ask for the offer in rupees on your piece and check the hallmark: see the <a href="{DIR}{SLUG_H}.html">BIS hallmark and HUID guide</a>.</li>
</ul>

<h2>How we made the tables</h2>
<p>Every figure is the 22K board rate that we saved for that date. The pavan column multiplies the gram rate by 8. The festival dates come from the panchang sources listed below, and we checked them against a second source for each festival.</p>"""
    faqs = [
        ("What was the gold rate on Akshaya Tritiya 2026 in Kerala?",
         f"The Kerala 22K board rate on 19 April 2026 was ₹{pg.inr(at)} per gram, or ₹{pg.inr(at * 8)} per pavan."),
        ("What was the gold rate on Onam (Thiruvonam) 2026 in Kerala?",
         f"The Kerala 22K board rate on 26 August 2026 was ₹{pg.inr(on)} per gram, or ₹{pg.inr(on * 8)} per pavan."),
        ("Does the gold rate always rise before Onam or Akshaya Tritiya?",
         "No. We have one year of daily records. In 2026 the rate was near a local high on both days, but that is two observations, not a rule. The rate mainly follows the international gold price and the rupee."),
        ("Is it cheaper to buy gold on a festival day?",
         "The board rate is the same in every shop on a given day and does not depend on whether it is a festival. Any saving would come from the shop's making-charge terms or offers, so compare the final bill in rupees.")]
    sources = [
        ("Drik Panchang: Akshaya Tritiya dates", "https://www.drikpanchang.com/hindu-festivals/akshaya-tritiya/akshaya-tritiya.html"),
        ("BankBazaar: Akshaya Tritiya 2026", "https://www.bankbazaar.com/indian-holiday/akshaya-tritiya.html"),
        ("Drik Panchang: Onam calendar 2026", "https://www.drikpanchang.com/festivals/onam/onam-calendar.html?year=2026"),
        ("OfficeHolidays: Thiruvonam in Kerala", "https://www.officeholidays.com/holidays/india/kerala/thiruvonam")]
    related = [(G6, "Festival and wedding demand: does it move Kerala gold rates?"),
               (DIR + SLUG_M + ".html", "Making charge on gold jewellery in Kerala"),
               ("gold-rate-history.html", "Kerala gold rate history"),
               (PAVAN, "1 pavan gold rate today in Kerala")]
    return _post_page(base, p, lead, keys, body, faqs, sources, related, updated)


# ---------------------------------------------------------------- index
def index(base, plist, updated):
    newest = max(p["modified"] for p in plist)
    first = sorted(plist, key=lambda p: p.get("published", PUBLISHED), reverse=True)
    p = dict(desc=("Analysis of Kerala's daily gold rate from our own saved data, and plain guides to buying, checking and selling gold in Kerala."),
             modified=newest, cover="Blog", slug="")
    cards = ""
    for i, q in enumerate(first):
        cards += (f'<article class="bcard{" feat" if i == 0 else ""}"><a class="bimg" href="{DIR}{q["slug"]}.html" tabindex="-1" aria-hidden="true">'
                  f'<img src="img/blog/{q["slug"]}.webp" width="600" height="{round(600 * _size(q["slug"])[1] / _size(q["slug"])[0])}" alt="{esc(q["alt"])}" loading="{"eager" if i == 0 else "lazy"}" decoding="async"></a>'
                  f'<div class="bcard-b"><p class="bmeta">{esc(q["cat"])} · {pg.dlabel(q.get("published", PUBLISHED), "en")}</p>'
                  f'<h2><a href="{DIR}{q["slug"]}.html">{esc(q["title"])}</a></h2><p>{esc(q["desc"])}</p>'
                  f'<a class="bmore" href="{DIR}{q["slug"]}.html">Read the article</a></div></article>')
    main = f"""<p class="crumb"><a href="./">Home</a> › Blog</p>
<figure class="bcover bhead"><img src="img/blog/blog-header.webp" width="1000" height="534" alt="Kerala Gold Rates Blog: open book with gold coins and a pen" fetchpriority="high" decoding="async"></figure>
<h1>Kerala Gold Rate Blog</h1>
<p class="lead">Rate analysis built from the Kerala gold rates we have saved (every day since 1 December 2025, mid-month rates before that), and plain guides for people who buy, check and sell gold in Kerala.</p>
<p class="stamp">By <a href="about.html">{AUTHOR}</a></p>
<div class="bgrid">{cards}</div>
<h2>Live gold rate pages</h2>
<p>The blog explains the numbers; these pages show them every morning: <a href="./">Kerala gold rate today</a> · <a href="{PAVAN}">1 pavan gold rate</a> · <a href="gold-rate-history.html">rate history</a> · <a href="{HUB}">gold buying guides</a>. The articles use the AKGSMA board rate, and outside sources are linked at the bottom of each post.</p>"""
    node = {"@type": "Blog", "@id": base + DIR + "#blog", "url": base + DIR, "name": "Kerala Gold Rate Blog", "inLanguage": "en-IN",
            "publisher": _publisher(base),
            "blogPost": [{"@type": "BlogPosting", "headline": q["title"][:110], "url": base + DIR + q["slug"] + ".html",
                          "datePublished": q.get("published", PUBLISHED), "image": base + "img/blog/" + q["slug"] + ".jpg", "author": _author(base)}
                         for q in first]}
    return _page(base, p, "index", [node], "Blog", main)


# extra "Keep reading" links, so that no post is left with only one or two links to it
MORE_READING = {
    SLUG_27: [SLUG_I, SLUG_Y],
    SLUG_J: [SLUG_I],
    SLUG_N: [SLUG_Y, SLUG_J, SLUG_I],
    SLUG_F: [SLUG_Y, SLUG_W],
    SLUG_I: [SLUG_J],
    SLUG_H: [SLUG_18],
    SLUG_M: [SLUG_18, SLUG_W],
    SLUG_L: [SLUG_W],
}


def all_pages(base, rate, date, updated, days, g):
    """Return {path: html} for the blog index and every post; also draws any missing cover images."""
    plist = posts(rate, date, days, g)
    try:
        blog_covers.ensure("cover-blog", "Kerala gold rate analysis and buying guides", "KERALA GOLD RATE BLOG", "coins")
        for p in plist:
            blog_covers.ensure(p["slug"], p["cover"], p["tag"], p["motif"], p.get("series"))
    except Exception as e:  # Pillow missing: keep the images already committed
        print("blog covers skipped:", e)
    global LISTING
    LISTING = [(DIR + p["slug"] + ".html", p["title"], p["modified"], p["slug"]) for p in plist]
    out = {INDEX: index(base, plist, updated)}
    for p in plist:
        if p["slug"] == SLUG_Y:
            out[DIR + p["slug"] + ".html"] = post_year(base, p, rate, date, days, updated)
        elif p["slug"] == SLUG_H:
            out[DIR + p["slug"] + ".html"] = post_hallmark(base, p, rate, date, updated)
        elif p["slug"] == SLUG_I:
            out[DIR + p["slug"] + ".html"] = post_iran(base, p, days, updated)
        elif p["slug"] == SLUG_J:
            out[DIR + p["slug"] + ".html"] = post_japan(base, p, rate, date, days, g, updated)
        elif p["slug"] == SLUG_27:
            out[DIR + p["slug"] + ".html"] = post_2027(base, p, rate, date, days, g, updated)
        elif p["slug"] == SLUG_W:
            out[DIR + p["slug"] + ".html"] = post_wedding(base, p, rate, date, days, updated)
        elif p["slug"] == SLUG_N:
            out[DIR + p["slug"] + ".html"] = post_november(base, p, rate, date, days, g, updated)
        elif p["slug"] == SLUG_F:
            out[DIR + p["slug"] + ".html"] = post_festivals(base, p, rate, date, days, g, updated)
        elif p["slug"] == SLUG_18:
            out[DIR + p["slug"] + ".html"] = post_18k(base, p, rate, date, updated)
        elif p["slug"] == SLUG_L:
            out[DIR + p["slug"] + ".html"] = post_loan(base, p, rate, date, updated)
        elif p["slug"] == SLUG_M:
            out[DIR + p["slug"] + ".html"] = post_making(base, p, rate, date, updated)
        else:
            out[DIR + p["slug"] + ".html"] = post_selling(base, p, rate, date, updated)
    titles = {p["slug"]: p["title"] for p in plist}
    for host, targets in MORE_READING.items():
        k = DIR + host + ".html"
        for t in targets:
            href = f'href="/{DIR}{t}.html"'
            if k in out and t in titles and href not in out[k]:
                out[k] = out[k].replace('<h2>Keep reading</h2>\n<ul class="list">',
                                        f'<h2>Keep reading</h2>\n<ul class="list"><li><a {href}>{esc(titles[t])}</a></li>', 1)
    return {k: _versioned(v) for k, v in out.items()}


def _versioned(html):
    """A replaced cover needs a new address, or phones keep showing the saved copy."""
    for slug, v in COVER_VER.items():
        for ext in ("jpg", "webp"):
            html = html.replace(f"{slug}.{ext}\"", f"{slug}.{ext}?v={v}\"")
    return html


def sitemap_xml(base):
    """Sitemap entries for the blog index and posts, each with its own real last-modified date and cover image."""
    if not LISTING:
        return ""
    newest = max(m for _, _, m, _ in LISTING)
    out = f"  <url>\n    <loc>{base}{DIR}</loc>\n    <lastmod>{newest}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.7</priority>\n  </url>\n"
    for path, title, mod, cov in LISTING:
        out += (f"  <url>\n    <loc>{base}{path}</loc>\n    <lastmod>{mod}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n"
                f"    <image:image><image:loc>{base}img/blog/{cov}.jpg</image:loc><image:title>{esc(title)}</image:title></image:image>\n  </url>\n")
    return out
