#!/usr/bin/env python3
"""Keep the search-engine parts of the site in step with data.json.

It rewrites, inside index.html, the blocks between these markers:
  <!--SEO:start--> ... <!--SEO:end-->    title, description, canonical, share tags, structured data
  <!--LEAD:start--> ... <!--LEAD:end-->  the one-sentence rate summary (visible text for crawlers)
  <!--STAMP:start--> ... <!--STAMP:end-->  the "Last updated" line next to the price
  <!--FAQ:start--> ... <!--FAQ:end-->    the questions and answers
and it writes sitemap.xml and robots.txt.

The site address comes from the CNAME file if there is one (custom domain),
otherwise it is the GitHub Pages address. Run `python3 seo.py` after adding or
changing CNAME. update_rates.py calls refresh() after every new rate.
"""
import html
import ratecalc as rc
from datetime import datetime, timedelta, timezone
import json
import os
import re

import pages_gen
import history_gen
import month_gen
import month_ml_gen
import linkboost
import covers
import fxcard
import pagefx
import blog_gen
import extra_gen
import gulf_gen
import gulf_country_gen
import guides_gen
import qa_gen
import qa_ml_gen
import guides_ml_gen

ROOT = os.path.dirname(os.path.abspath(__file__))
GITHUB_URL = "https://emailtosubinkannan-hue.github.io/Kerala-Gold-Rate/"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

FAQ = [
    ('How many grams are in 1 pavan of gold?',
     '1 pavan (also written sovereign) is 8 grams. To get the price of 1 pavan, multiply the per-gram rate by 8. Half a pavan is 4 grams and a quarter pavan is 2 grams.'),
    ("What is the difference between 22K and 24K gold?",
     "24K gold is almost pure (99.9%) and is mostly sold as coins and bars. 22K gold is about 91.6% gold mixed with other metals such as copper or silver, which makes it strong enough for jewellery. Kerala jewellers price ornaments at the 22K rate."),
    ("Why is the price at the jeweller higher than the gold rate?",
     "The gold rate is the price of the gold only. The jeweller adds making charges (a percentage that depends on the design), 3% GST on the gold value plus making charges, and a small hallmarking fee. Use the jewellery price calculator on this page to estimate the final bill."),
    ("Why does the gold rate change?",
     "Kerala rates follow international gold prices and the dollar-rupee exchange rate, and are also affected by import duty and local demand. The day’s rate is usually announced in the morning and can be revised later the same day when markets move sharply."),
    ("Is the gold rate the same in every Kerala jeweller?",
     "Most jewellers in Kerala follow the daily rate announced by the All Kerala Gold & Silver Merchants Association (AKGSMA), so the gold rate is usually the same across the state. Making charges and discounts differ from shop to shop."),
    ("Is it a good time to buy gold today?",
     "See the purchasing guide, market analysis, global drivers and buying strategy on this page. They use the last year of 22K prices to show the trend, momentum, support and resistance, add international gold, the dollar-rupee rate and recent gold headlines, and suggest whether to buy now, buy in parts or wait. It is a rule-based guide, not financial advice."),
    ("Where do these rates come from?",
     "The 22K rate is the official daily board rate of the All Kerala Gold & Silver Merchants Association (AKGSMA), read from akgsma.com. The 18K rate is the board's own figure once it has posted today's rate, and is calculated from 22K until then. 24K and other karats are calculated from 22K. When AKGSMA has not yet posted the day's rate, the latest rate from public Kerala gold-rate websites is shown until it does. The charts are built from the daily rates saved on this page. International gold and dollar-rupee prices come from public market-data feeds, and headlines from Google News."),
    ("How much is 10 grams of 22K gold in Kerala?",
     "Multiply the 22K rate per gram by 10. The gold price calculator on this page works out the price for any weight in grams, pavan or tola, and adds making charges and 3% GST if you want them."),
    ("What is a tola, and does Kerala use it?",
     "Kerala quotes gold by the pavan (8 grams), not the tola. A tola is about 11.66 grams, although some markets round it to 10 grams. Multiply the per-gram rate by the weight to get the price in any unit."),
    ("What does 916 mean on gold jewellery?",
     "916 is the BIS hallmark purity mark for 22K gold, which is 91.6% pure. On a hallmarked piece, look for the BIS logo, the 916 purity mark and the 6-character HUID code."),
    ("What is the AKGSMA gold rate today?",
     "The All Kerala Gold & Silver Merchants Association (AKGSMA) announces a daily board rate that most Kerala jewellers follow. This page shows that 22K rate per gram and per pavan (8 g) at the top, and works out 24K and 18K from it. It updates by itself when AKGSMA posts the new rate. Until then, the latest public rate is shown."),
    ("When is the Kerala gold rate announced each day?",
     "The day's rate is usually announced in the morning and can be revised later the same day if markets move sharply. This page updates by itself when the new rate is available."),
    ('What is the 22 carat gold rate in Kerala today?',
     "22 carat (22K, 916) is the gold Kerala jewellers use for ornaments, and the AKGSMA board rate is quoted for it. Today's 22 carat rate per gram and per pavan (8 g) is at the top of this page, with its change from yesterday. It is 91.6% pure gold; the rest is copper or silver for strength."),
    ('What is the 24 carat gold rate in Kerala today?',
     "24 carat (24K) is 99.9% pure gold, sold mostly as coins and bars. This page works it out from the 22 carat board rate (24 ÷ 22 of the 22 carat price). To see today's rate, tap 24K at the top of this page, or choose 24K in the jewellery price calculator for any weight. Jewellery is priced at 22 carat, so you do not pay the 24 carat rate for ornaments."),
    ('What is the 18 carat gold rate in Kerala today?',
     "18 carat (18K) is 75% gold and is often used for diamond-studded and lightweight jewellery. This page shows the AKGSMA board's 18 carat rate once it has posted today's figure, and works it out from the 22 carat rate until then. Tap 18K at the top of this page to see it, or choose 18K in the jewellery price calculator for any weight. Shops can price 18 carat pieces differently, so check with your jeweller."),
    ('Is the gold rate the same in every Kerala district?',
     'Usually yes. Kerala jewellers mostly follow one daily AKGSMA rate, so the 22 carat rate is the same in Thiruvananthapuram, Kochi (Ernakulam), Kozhikode, Thrissur, Kannur and every other district on a given day. Making charges, discounts and offers differ from shop to shop. Each district also has its own page on this site.'),
]

# the 22 carat question and the other carat questions come first (the first five show before 'See more')
FAQ = [FAQ[i - 1] for i in (13, 1, 14, 15, 2, 3, 4, 5, 6, 16, 7, 8, 9, 10, 11, 12)]


def date_short(date):
    y, m, d = date.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]}"


def base_url():
    try:
        with open(os.path.join(ROOT, "CNAME"), encoding="utf-8") as f:
            d = f.read().strip()
        if d:
            return f"https://{d}/"
    except FileNotFoundError:
        pass
    return GITHUB_URL


def inr(n):
    """Indian digit grouping: 1,23,456"""
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def latest_rate(today):
    for k in ("e", "a", "m"):
        if today.get(k):
            return today[k]
    return None


def label(date):
    y, m, d = date.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def esc(s):
    return html.escape(s, quote=True)


def head_block(base, rate, date, updated, lang="en", faqs=None):
    """The <head> SEO block. lang="ml" makes the Malayalam copy of the home page (ml/index.html)."""
    ml = lang == "ml"
    g, p = inr(rate), inr(rate * 8)
    if ml:
        t = pages_gen.TX["ml"]
        f = {"d": pages_gen.dlabel(date, "ml"), "g": g, "p": p, "g24": inr(rc.gram(rate, 24)), "g18": inr(rc.gram(rate, 18))}
        title, desc = t["home_title"].format(**f), t["home_desc"].format(**f)
        url, pre, loc, alt_loc, inlang = base + "ml/", "../", "ml_IN", "en_IN", "ml-IN"
        img_alt = f"ഇന്നത്തെ കേരള സ്വർണവില ({pages_gen.dlabel(date, 'ml')}): 22K ഒരു പവൻ ₹{p}, ഗ്രാമിന് ₹{g}"
        site_desc = "കേരളത്തിലെ ഇന്നത്തെ 22K സ്വർണവില ഗ്രാമിനും പവനും, ചാർട്ടുകളും വാങ്ങൽ ഗൈഡും."
    else:
        title = f"Kerala Gold Rate Today {date_short(date)} (AKGSMA): 1 Pavan ₹{p}"
        desc = (f"AKGSMA gold rate today, {' '.join(label(date).split()[:2])}: 22K ₹{g} per gram, 1 pavan ₹{p}. "
                f"24K ₹{inr(round(rc.gram(rate, 24)))}, 18K ₹{inr(round(rc.gram(rate, 18)))} per gram. Updated daily with price history.")
        url, pre, loc, alt_loc, inlang = base, "", "en_IN", "ml_IN", "en-IN"
        img_alt = f"Kerala gold rate today ({pages_gen.dlabel(date, 'en')}): 1 pavan 22K ₹{p}, 22K ₹{g}/g, 24K ₹{inr(rc.gram(rate, 24))}/g, 18K ₹{inr(rc.gram(rate, 18))}/g"
        site_desc = "Today's 22K gold rate in Kerala per gram and per pavan, with charts and a buying guide."
    faq_ld = [{"@type": "Question", "name": q,
               "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in (faqs or FAQ)]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": base + "#website", "url": base, "name": "Kerala Gold Rate",
         "alternateName": BRAND_NAMES, "description": site_desc, "inLanguage": ["en-IN", "ml-IN"], "publisher": {"@id": base + "#org"}},
        {"@type": "Organization", "@id": base + "#org", "name": "Kerala Gold Rate", "alternateName": BRAND_NAMES, "url": base,
         "logo": {"@type": "ImageObject", "url": base + "icon-512.png", "width": 512, "height": 512},
         "sameAs": ["https://www.instagram.com/keralagoldrates.in/"]},
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc,
         "isPartOf": {"@id": base + "#website"}, "inLanguage": inlang, "dateModified": updated, "isBasedOn": pages_gen.BASED_ON,
         "primaryImageOfPage": {"@type": "ImageObject", "url": base + "img/home/kerala-gold-rate-today.jpg", "width": 1200, "height": 675},
         "about": {"@type": "Thing", "name": "Gold price in Kerala"}},
        {"@type": "FAQPage", "@id": url + "#faq", "isPartOf": {"@id": url + "#webpage"}, "mainEntity": faq_ld},
    ]}
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    lines = [
        f"<title>{esc(title)}</title>",
        f'<meta name="description" content="{esc(desc)}">',
        f'<link rel="canonical" href="{url}">',
        f'<link rel="alternate" hreflang="en-IN" href="{base}">',
        f'<link rel="alternate" hreflang="ml-IN" href="{base}ml/">',
        f'<link rel="alternate" hreflang="x-default" href="{base}">',
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Kerala Gold Rate">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{base}img/rate-kerala.jpg">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{esc(img_alt)}">',
        f'<meta property="og:updated_time" content="{esc(updated)}">',
        f'<meta property="og:locale" content="{loc}">',
        f'<meta property="og:locale:alternate" content="{alt_loc}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc(title)}">',
        f'<meta name="twitter:description" content="{esc(desc)}">',
        f'<meta name="twitter:image" content="{base}img/rate-kerala.jpg">',
        f'<meta name="twitter:image:alt" content="{esc(img_alt)}">',
        f'<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">',
        f'<link rel="icon" href="{pre}icon-192.png" sizes="192x192" type="image/png">',
        f'<link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">',
        f'<link rel="manifest" href="{pre}manifest.webmanifest?v=5">',
        f'<script type="application/ld+json">{ld_json}</script>',
    ]
    return "\n".join(lines)


def lead_text(rate, date, updated=""):
    t = ""
    try:
        dt = datetime.fromisoformat(updated).astimezone(timezone(timedelta(hours=5, minutes=30)))
        t = f" Updated {dt.hour % 12 or 12}:{dt.minute:02d} {'AM' if dt.hour < 12 else 'PM'} IST."
    except Exception:
        pass
    return (f"Kerala gold rate today ({label(date)}): 22 carat (22K) gold is ₹{inr(rate)} per gram "
            f"and ₹{inr(rate * 8)} per pavan (8 g)." + t)


GUIDE_LINKS = [
    ("gold-rate-1-pavan-kerala.html", "1 pavan gold rate today", "1 പവൻ സ്വർണവില ഇന്ന്", True),
    ("gold-rate-1-gram-22k-today.html", "1 gram gold rate today", "1 ഗ്രാം 22K സ്വർണവില ഇന്ന്", True),
    ("will-gold-rate-increase-in-kerala.html", "Will the gold rate increase in Kerala?", "കേരളത്തിൽ സ്വർണവില കൂടുമോ?", True),
    ("guide-how-kerala-gold-rate-is-decided.html", "How the Kerala rate is decided", "കേരളത്തിലെ സ്വർണവില എങ്ങനെ നിശ്ചയിക്കുന്നു", False),
    ("guide-22k-916-vs-24k-vs-18k-gold-kerala.html", "22K vs 24K vs 18K", "22K, 24K, 18K വ്യത്യാസം", False),
    ("guide-gold-jewellery-price-calculation-kerala.html", "How jewellery price is calculated", "ആഭരണ വില കണക്കാക്കുന്ന വിധം", False),
    ("guide-who-controls-gold-price-buyers-sellers.html", "Who controls the gold price", "സ്വർണവില ആരാണ് നിയന്ത്രിക്കുന്നത്", True),
    ("guide-world-gold-price-to-kerala-rate.html", "World gold price to Kerala rate", "അന്താരാഷ്ട്ര സ്വർണവിലയും കേരള നിരക്കും", True),
    ("guide-festival-wedding-demand-kerala-gold-rate.html", "Festival and wedding demand", "ഉത്സവ, വിവാഹ ഡിമാൻഡ്", True),
    ("gulf-gold-rate-today.html", "Gulf gold rate today", "ഗൾഫ് സ്വർണവില ഇന്ന്", True),
    ("uae-gold-rate-today.html", "UAE gold rate today", "യുഎഇ സ്വർണവില ഇന്ന്", True),
    ("saudi-gold-rate-today.html", "Saudi gold rate today", "സൗദി സ്വർണവില ഇന്ന്", True),
    ("qatar-gold-rate-today.html", "Qatar gold rate today", "ഖത്തർ സ്വർണവില ഇന്ന്", True),
    ("kuwait-gold-rate-today.html", "Kuwait gold rate today", "കുവൈറ്റ് സ്വർണവില ഇന്ന്", True),
    ("oman-gold-rate-today.html", "Oman gold rate today", "ഒമാൻ സ്വർണവില ഇന്ന്", True),
    ("bahrain-gold-rate-today.html", "Bahrain gold rate today", "ബഹ്റൈൻ സ്വർണവില ഇന്ന്", True),
    ("gold-rate-dubai-vs-kerala.html", "Dubai vs Kerala gold rate", "ദുബായ് vs കേരള സ്വർണവില", False),
    ("gold-rate-history.html", "Gold rate history", "സ്വർണവില ചരിത്രം", False),
    ("blog/", "Gold blog", "ഗോൾഡ് ബ്ലോഗ് (English)", False),
    ("gold-guides.html", "All gold guides", "എല്ലാ ഗൈഡുകളും", False),
]


HOME_GUIDES = ["gold-rate-1-pavan-kerala.html", "gold-rate-1-gram-22k-today.html", "will-gold-rate-increase-in-kerala.html",
               "guide-how-kerala-gold-rate-is-decided.html", "guide-gold-jewellery-price-calculation-kerala.html", "gold-guides.html"]
GULF_SHORT = [("uae-gold-rate-today.html", "UAE", "യുഎഇ"), ("saudi-gold-rate-today.html", "Saudi", "സൗദി"),
              ("qatar-gold-rate-today.html", "Qatar", "ഖത്തർ"), ("kuwait-gold-rate-today.html", "Kuwait", "കുവൈറ്റ്"),
              ("oman-gold-rate-today.html", "Oman", "ഒമാൻ"), ("bahrain-gold-rate-today.html", "Bahrain", "ബഹ്റൈൻ")]


def guides_nav(lang="en"):
    """Short link lines on the home page (static HTML so crawlers and visitors find them): a few guides, then the Gulf country pages."""
    if lang == "bi":   # root home page: English links, wording follows the language switch
        both = lambda e, m: f'<span class="bi"><span class="s-en">{e}</span><span class="s-ml" lang="ml">{m}</span></span>'
        names = {h: (e, m) for h, e, m, _ in GUIDE_LINKS}
        a = [f'<a href="{h}">{both(*names[h])}</a>' for h in HOME_GUIDES]
        g = [f'<a href="{h}">{both(e, m)}</a>' for h, e, m in GULF_SHORT]
        return (f'<b>{both("Read more:", "വായിക്കാം:")}</b> ' + " · ".join(a) + "<br>" +
                f'<b>{both("Gulf gold rates:", "ഗൾഫ് സ്വർണവില:")}</b> ' + " · ".join(g))
    ml = lang == "ml"
    by = {h: (e, m, loc) for h, e, m, loc in GUIDE_LINKS}
    def href(h, loc):
        return h if (not ml or loc) else "../" + h
    a = []
    for h in HOME_GUIDES:
        e, m, loc = by[h]
        a.append(f'<a href="{href(h, loc)}">{m if ml else e}</a>')
    g = [f'<a href="{href(h, True)}">{m if ml else e}</a>' for h, e, m in GULF_SHORT]
    lead = "<b>വായിക്കാം:</b> " if ml else "<b>Read more:</b> "
    gl = ("<b>ഗൾഫ് സ്വർണവില:</b> " if ml else "<b>Gulf gold rates:</b> ")
    return lead + " · ".join(a) + "<br>" + gl + " · ".join(g)


def faq_block(faqs=None, ml=False):
    out = []
    for i, (q, a) in enumerate(faqs or FAQ, 1):
        out.append(f'<details><summary data-i18n-html="faq{i}_q">{html.escape(q, quote=False) if not ml else q}</summary>'
                   f'<div class="gd" data-i18n-html="faq{i}_a">{html.escape(a, quote=False) if not ml else a}</div></details>')
    return "\n".join(out)


def ml_faqs(text):
    """The Malayalam FAQ strings already stored in index.html's ML dictionary (keys '#faqN_q' / '#faqN_a')."""
    out = []
    for n in range(1, len(FAQ) + 1):
        pair = []
        for k in "qa":
            m = re.search(r'"#faq%d_%s":("(?:[^"\\]|\\.)*")' % (n, k), text)
            if not m:
                return None
            pair.append(json.loads(m.group(1)))
        out.append(tuple(pair))
    return out


def ml_dict(text):
    """The Malayalam strings from the page script (English text -> Malayalam)."""
    m = re.search(r"\nvar ML=\{(.*?)\n\};", text, re.S)
    d = {}
    more = re.findall(r"Object\.assign\(ML,\{(.*?)\}\)", text, re.S)
    for k, v in re.findall(r'"((?:[^"\\]|\\.)*)":"((?:[^"\\]|\\.)*)"', "\n".join(([m.group(1)] if m else []) + more)):
        try:
            d[json.loads('"' + k + '"')] = json.loads('"' + v + '"')
        except ValueError:
            pass
    return d


def ml_top(out):
    """Write the Malayalam text of the top of the page (title block, tab bar, language button) into the HTML.
    Otherwise the page opens in English and the script swaps the words a moment later, which moves the
    layout. The script then finds Malayalam already in place and leaves it as it is."""
    ml = ml_dict(out)
    a = out.find('<header class="hero" id="today">')
    b = out.find("</nav>", a)
    if a < 0 or b < 0 or not ml:
        return out
    seg = out[a:b + 6]

    def plain(m):
        k = html.unescape(m.group(3).strip())
        return m.group(1) + (esc(ml[k]) if k in ml else m.group(3)) + m.group(4)
    seg = re.sub(r"(<(\w+)[^>]*\bdata-i18n(?![-\w])[^>]*>)([^<]+)(</\2>)", plain, seg)

    def put(seg, ident, value):
        pat = re.compile(r'(<(\w+)[^>]*\bid="' + ident + r'"[^>]*>)([^<]*)(</\2>)')
        return pat.sub(lambda m: m.group(1) + esc(value) + m.group(4), seg, count=1)
    seg = put(seg, "hml", "കേരള സ്വർണവില")
    seg = put(seg, "hh1", "ഇന്നത്തെ സ്വർണവില")
    badge = VERIFIED if re.search(r'id="vft">' + VERIFIED + '<', seg) else REPORTED
    for ident, key in (("vft", badge), ("pvl", "{0} Karat Gold (1 pavan / sovereign, 8 g)")):
        if key in ml:
            seg = put(seg, ident, ml[key].replace("{0}", "22"))
    seg = seg.replace('<button type="button" class="lgt" id="lgt" lang="ml" aria-label="ഭാഷ മലയാളത്തിലേക്ക് മാറ്റുക">മലയാളം</button>',
                      '<button type="button" class="lgt" id="lgt" lang="en" aria-label="Change language to English">English</button>')
    return out[:a] + seg + out[b + 6:]


def _close(seg, start, name):
    """Index of the closing tag that matches the element opened just before `start`."""
    depth = 1
    for m in re.compile(r"<(/?)%s(?=[\s/>])[^>]*>" % name).finditer(seg, start):
        depth += -1 if m.group(1) else 1
        if not depth:
            return m.start(), m.end()
    return None


def _ml_segment(seg, ml, labels):
    # English halves of the bilingual text are not needed on the Malayalam page
    while True:
        m = re.search(r'<(\w+) class="s-en"[^>]*>', seg)
        if not m:
            break
        c = _close(seg, m.end(), m.group(1))
        if not c:
            break
        seg = seg[:m.start()] + seg[c[1]:]
    out, pos = [], 0
    for m in re.finditer(r'<(\w+)\b[^<>]*?\sdata-i18n-html="([^"]+)"[^<>]*>', seg):
        c = _close(seg, m.end(), m.group(1))
        v = ml.get("#" + m.group(2))
        if c and v and m.start() >= pos:
            out.append(seg[pos:m.end()] + v)
            pos = c[0]
    seg = "".join(out) + seg[pos:]

    def plain(m):
        k = html.unescape(m.group(3).strip())
        return m.group(1) + (esc(ml[k]) if k in ml else m.group(3)) + m.group(4)
    seg = re.sub(r"(<(\w+)\b[^<>]*?\sdata-i18n(?![-\w])[^<>]*>)([^<]+)(</\2>)", plain, seg)

    def holder(m):
        k = html.unescape(m.group(2))
        return m.group(1) + (esc(ml[k]) if k in ml else m.group(2)) + m.group(3)
    seg = re.sub(r'(<[^<>]*\sdata-i18n-ph\b[^<>]*?\splaceholder=")([^"]*)(")', holder, seg)
    seg = re.sub(r'(<[^<>]*?\splaceholder=")([^"]*)("[^<>]*\sdata-i18n-ph\b)', holder, seg)
    for ident, key, args in ML_BY_ID:
        if key in ml:
            v = ml[key]
            for n, a in enumerate(args):
                v = v.replace("{%d}" % n, a)
            seg = re.sub(r'(<(\w+)[^<>]*?\sid="%s"[^<>]*>)([^<]*)(</\2>)' % ident,
                         lambda m, v=v: m.group(1) + esc(v) + m.group(4), seg, count=1)
    for en, m_ in ML_STATIC:
        seg = seg.replace(en, m_)

    def attr(m):
        k = html.unescape(m.group(2))
        return '%s="%s"' % (m.group(1), esc(labels[k]) if k in labels else m.group(2))
    seg = re.sub(r'\b(aria-label|alt|title)="([^"]*)"', attr, seg) if labels else seg

    def words(m):
        t = m.group(0)
        for n, (a, b) in enumerate(zip(MON_EN3, MON_ML)):
            t = re.sub(r"\b(\d{1,2}) %s\b" % a, lambda x, b=b: x.group(1) + " " + b, t)
        return pagefx._ml_text(t)
    return re.sub(r">[^<]+<", words, seg)


MON_EN3 = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MON_ML = ["ജനു", "ഫെബ്", "മാർ", "ഏപ്രി", "മേയ്", "ജൂൺ", "ജൂലൈ", "ഓഗ", "സെപ്", "ഒക്ടോ", "നവം", "ഡിസം"]
# elements the page script fills later: id, dictionary key, values
ML_BY_ID = [("svh1", "Kerala Silver Rate Today", ()), ("svvft", "AKGSMA Board Silver Rate", ()),
            ("svpl", "Silver (1 kg)", ()), ("cx-uu", "pav", ()), ("cx-t0", "{0} rate per gram", ("22K",)),
            ("cx-t1", "Gold value ({0})", ("22K",)), ("cx-t2", "Making ({0}%)", ("10",)), ("cx-t3", "GST (3%)", ())]
ML_STATIC = [
    ('style="font-size:13px">8g</span>', 'style="font-size:13px">8</span>'),
    ('<span class="m-only" data-i18n>ദിവസേനയുള്ള ചാർട്ടുകൾ</span><span class="d-only" data-i18n>ദിവസേനയുള്ള ചാർട്ടുകൾ</span>',
     '<span data-i18n>ദിവസേനയുള്ള ചാർട്ടുകൾ</span>'),
    ("Today's rates are written in plain text on this page. Turn on JavaScript for the live charts, market analysis and calculator.",
     "ഇന്നത്തെ നിരക്കുകൾ ഈ പേജിൽ എഴുതി നൽകിയിട്ടുണ്ട്. തത്സമയ ചാർട്ടുകൾക്കും വിപണി വിശകലനത്തിനും കാൽക്കുലേറ്ററിനും ജാവാസ്ക്രിപ്റ്റ് ഓണാക്കുക."),
]


def ml_static(out):
    """Write Malayalam into the HTML of ml/index.html, so it is Malayalam before (and without) the script."""
    ml = ml_dict(out)
    if not ml:
        return out
    m = re.search(r"\nvar MLA=(\{.*?\});\n", out, re.S)
    labels = json.loads(m.group(1)) if m else {}
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", out, flags=re.S)
    return "".join(p if i % 2 else _ml_segment(p, ml, labels) for i, p in enumerate(parts))


def ml_copy(text, base, rate, date, updated):
    """Build ml/index.html: the very same page, opened in Malayalam, one folder deeper."""
    faqs = ml_faqs(text)
    if not faqs:
        return None
    # 1) point every relative address one folder up (the data files, icons, info pages)
    def up(m):
        v = m.group(2)
        if v.startswith(("#", "/", "../", "http:", "https:", "data:", "mailto:", "tel:", "javascript:", "'", "+")):
            return m.group(0)   # also leave script-built links alone, e.g. href="'+esc(u)+'" (news headlines)
        return f'{m.group(1)}="../{v}"'
    out = re.sub(r'\b(href|src)="([^"]*)"', up, text)
    out = out.replace('href="../gulf-gold-rate-today.html"', 'href="gulf-gold-rate-today.html"')   # the Malayalam Gulf page
    for _s in ("uae", "saudi", "qatar", "kuwait", "oman", "bahrain"):   # the Malayalam country pages
        out = out.replace(f'href="../{_s}-gold-rate-today.html"', f'href="{_s}-gold-rate-today.html"')
    out = out.replace("register('sw.js')", "register('../sw.js',{scope:'../'})")
    out = out.replace("fetch('market.json?'", "fetch('../market.json?'")
    out = out.replace("fetch('global.json?'", "fetch('../global.json?'").replace("fetch('data.json?'", "fetch('../data.json?'")
    out = out.replace("register('sw.js')", "register('../sw.js')")
    # 2) open in Malayalam, never ask for the language, and make the language button go to the English page
    out = out.replace('<html lang="en">', '<html lang="ml" translate="no" class="notranslate">', 1)
    out = re.sub(r"<script>try\{var _l=localStorage\.getItem\(\"kgr_lang\"\).*?</script>",
                 '<script>document.documentElement.lang="ml"</script>', out, count=1, flags=re.S)
    old = "setLang(st==='ml'?'ml':'en',false);"
    new = "setLang('ml',false);"
    assert old in out
    out = out.replace(old, new, 1)
    old = "$('lgt').onclick=function(){setLang(LANG==='ml'?'en':'ml',true)};"
    new = "$('lgt').onclick=function(){try{localStorage.setItem('kgr_lang','en')}catch(e){}location.href='../'};"
    assert old in out
    out = out.replace(old, new, 1)
    # 3) Malayalam text that crawlers can read without running the script
    out = swap(out, "SEO", head_block(base, rate, date, updated, "ml", faqs))
    t = pages_gen.TX["ml"]
    lead = t["lead"].format(where=t["where_home"], d=pages_gen.dlabel(date, "ml"), g=inr(rate), p=inr(rate * 8))
    out = swap(out, "LEAD", f'<p class="lead sr" id="lead">{esc(lead)}</p>')
    out = swap(out, "STAMP", pages_gen.stamp_html(updated, "ml", short=True))
    out = swap(out, "FAQ", faq_block(faqs, ml=True))
    out = swap(out, "CITIES", pages_gen.cities_nav(base, "ml"))
    out = swap(out, "DISTRICTS", pages_gen.districts_grid("ml"))
    out = swap(out, "GUIDES", guides_nav("ml"))
    out = ml_top(out)
    out = ml_static(out)
    return out


BRAND_NAMES = ["keralagoldrates.in", "KeralaGoldRates", "Kerala Gold Rates"]


VERIFIED, REPORTED = "Verified AKGSMA Board Rate", "Reported rate, awaiting AKGSMA"


def ssr_hero(text, rate, verified=False, date=None, days=None):
    """Put today's figures straight into the page HTML (the script keeps them live), so crawlers and AI tools that do not run
    JavaScript read real numbers instead of a dash. data-v matches, so the count-up does not replay on load."""
    r = int(round(rate))
    text, n1 = re.subn(r'(<b id="r22")[^>]*>[^<]*(</b>)', lambda m: f'{m.group(1)} data-v="{r}">\u20b9{inr(r)}{m.group(2)}', text, count=1)
    text, n2 = re.subn(r'(<div class="pv" id="rp")[^>]*>[^<]*(</div>)', lambda m: f'{m.group(1)} data-v="{r * 8}">\u20b9{inr(r * 8)}{m.group(2)}', text, count=1)
    if not (n1 and n2):
        raise SystemExit("hero figures not found in index.html")
    # the tick and the word "Verified" only when today's rate was read from akgsma.com
    text = re.sub(r'<div class="vf(?: on)?" id="vf"', '<div class="vf%s" id="vf"' % (" on" if verified else ""), text, count=1)
    text = re.sub(r'(<span id="vft"[^>]*>)[^<]*(</span>)', lambda m: m[1] + (VERIFIED if verified else REPORTED) + m[2], text, count=1)
    if date and days:                       # the 30-day figures under the chart (per pavan), same rule as the script
        start = (datetime.fromisoformat(date) - timedelta(days=29)).date().isoformat()
        past = {k: v for k, v in days.items() if start <= k < date}
        vals = [v * 8 for v in past.values()] + [r * 8]
        prev = days[max(k for k in days if k < date)]
        d = int(round((r - prev) * 8))
        note = "No change since yesterday" if not d else f"{'▲' if d > 0 else '▼'} \u20b9{inr(abs(d))} vs previous day"
        for ident, val in (("r30t", f"\u20b9{inr(r * 8)}"), ("r30h", f"\u20b9{inr(max(vals))}"), ("r30l", f"\u20b9{inr(min(vals))}"), ("r30c", note)):
            text = re.sub(r'(<(\w+) id="' + ident + r'">)[^<]*(</\2>)', lambda m: m[1] + val + m[3], text, count=1)
    return text


def swap(text, name, new):
    pat = re.compile(r"(<!--" + name + r":start-->)(.*?)(<!--" + name + r":end-->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"marker {name} not found in index.html")
    return pat.sub(lambda m: m.group(1) + "\n" + new + "\n" + m.group(3), text, count=1)


def write_if_changed(path, content):
    if path.endswith('.html'):
        rel_ = os.path.relpath(path, ROOT)
        content = pagefx.tag(rel_, pagefx.decorate(rel_, content))
    old = None
    try:
        with open(path, encoding="utf-8") as f:
            old = f.read()
    except FileNotFoundError:
        pass
    if old == content:
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return True


INFO_PAGES = ["about.html", "contact.html", "privacy.html", "widget.html"]


def info_pages(base):
    """Keep each info page's canonical address in step with the site address (custom domain)."""
    changed = False
    for name in INFO_PAGES:
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        new = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{base}{name}">', text, count=1)
        changed |= write_if_changed(path, new)
    return changed


def _img_tag(base, u):
    """Image-sitemap entry for district pages (English and Malayalam)."""
    import re
    m = re.search(r"gold-rate-([a-z]+)\.html$", u)
    if not m or m.group(1) not in {c[0] for c in pages_gen.CITIES}:
        return ""
    name = next(c[1] for c in pages_gen.CITIES if c[0] == m.group(1))
    return f"    <image:image><image:loc>{base}img/rate-{m.group(1)}.jpg</image:loc><image:title>{name} gold rate today</image:title></image:image>\n"


def llms_txt(base, days):
    """llms.txt for AI agents: generated so it always lists every main page (kept short, plain Markdown)."""
    L = lambda path, text, desc="": f"- [{text}]({base}{path})" + (f": {desc}" if desc else "")
    cities = ", ".join(f"[{c[1]}]({base}gold-rate-{c[0]}.html)" for c in pages_gen.CITIES)
    months = ", ".join(f"[{month_gen.name(m)}]({base}{month_gen.slug(m)})" for m in sorted(month_gen.months(days), reverse=True)[:6])
    out = [
        "# Kerala Gold Rate",
        "",
        "> Free, ad-free website showing today's Kerala 22K gold rate per gram and per pavan (8 g), with 24K and 18K rates, charts, history, guides and a jewellery price calculator. English and Malayalam.",
        "",
        "The 22K rate is the daily board rate of the All Kerala Gold & Silver Merchants Association (AKGSMA) when it is available. Until AKGSMA posts the day's rate, the latest rate from public Kerala gold-rate websites is shown, and the page says so. The site is independent and not connected to AKGSMA. Rates are indicative; making charges, GST and hallmarking are extra. Updated several times a day.",
        "",
        "## Main pages",
        L("", "Gold rate today in Kerala", "22K, 24K and 18K rates, charts, buy-or-wait guide, calculator"),
        L("ml/", "Malayalam version", "ഇന്നത്തെ സ്വർണവില"),
        L("gold-rate-1-pavan-kerala.html", "1 pavan gold rate today", "price by weight, from a quarter pavan to 50 pavan"),
        L("gold-rate-1-gram-22k-today.html", "1 gram gold rate today", "22K per gram and by weight"),
        L("gold-rate-24-carat-kerala.html", "24 carat gold rate today", "999 gold per gram, 8 g and 10 g, worked out from the 22K board rate"),
        L("gold-rate-news-kerala.html", "Kerala gold price news", "dated daily summary of the last 30 days, written from the saved rates"),
        L("gold-rate-history.html", "Kerala gold rate history", "monthly average, highest and lowest 22K price since 2025"),
        L("highest-gold-rate-kerala.html", "Highest gold rate in Kerala", "record 22K price and date"),
        L("will-gold-rate-increase-in-kerala.html", "Will the gold rate increase in Kerala?"),
        L("about.html", "About and data sources"),
        "",
        "## District pages",
        cities,
        "",
        "## Gulf gold rates",
        ", ".join(f"[{n}]({base}{s})" for n, s in [("Gulf hub", "gulf-gold-rate-today.html"), ("UAE", "uae-gold-rate-today.html"), ("Saudi Arabia", "saudi-gold-rate-today.html"), ("Qatar", "qatar-gold-rate-today.html"), ("Kuwait", "kuwait-gold-rate-today.html"), ("Oman", "oman-gold-rate-today.html"), ("Bahrain", "bahrain-gold-rate-today.html"), ("Dubai vs Kerala", "gold-rate-dubai-vs-kerala.html")]),
        "",
        "## Guides",
        L("gold-guides.html", "All gold buying guides"),
    ]
    out += [L(h, A_[0]) for h, A_ in linkboost.A.items() if h.startswith("guide-")]
    out += ["", "## Blog", L("blog/", "Kerala Gold Rate Blog", "rate analysis and gold buying guides by the Kerala Gold Rates Research Team")]
    out += [L(path, title) for path, title, _m, _c in blog_gen.LISTING]
    if months:
        out += ["", "## Monthly daily-rate pages", months]
    out += [
        "",
        "## Data",
        L("gold-rate-kerala.csv", "Kerala gold rate data (CSV)", "every saved day, 22K per gram and pavan plus 24K and 18K per gram; free to reuse with a link to the history page"),
        L("data.json", "data.json", "saved daily 22K rates per gram (JSON)"),
        "",
    ]
    return "\n".join(out)


def refresh(data=None):
    if data is None:
        with open(os.path.join(ROOT, "data.json"), encoding="utf-8") as f:
            data = json.load(f)
    today = data["today"]
    rate = latest_rate(today)
    if not rate:
        return False
    base = base_url()
    date = today["date"]
    updated = data.get("updated") or date
    try:
        import cards_gen
        cards_gen.make_all(data, [(c[0], c[1]) for c in pages_gen.CITIES])
    except Exception as e:  # Pillow missing: keep the last images
        print("rate cards skipped:", e)
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    text = swap(text, "SEO", head_block(base, rate, date, updated))
    text = swap(text, "LEAD", f'<p class="lead sr" id="lead">{esc(lead_text(rate, date, updated))}</p>')
    text = swap(text, "STAMP", pages_gen.stamp_html(updated, "en", short=True))
    text = swap(text, "FAQ", faq_block())
    text = swap(text, "RATES", pages_gen.home_rates_html(rate, today.get("r18"), date, data.get("days", {})))
    try:
        with open(os.path.join(ROOT, "global.json"), encoding="utf-8") as f:
            _g = json.load(f)
    except (OSError, ValueError):
        _g = {}
    text = swap(text, "UPDATE", pages_gen.home_daily_update(rate, date, data.get("days", {}), _g))
    text = swap(text, "JUMP", pages_gen.home_jump_index())
    _sm = pages_gen.home_summary_lines(rate, date, data.get("days", {}))
    for _k in ("CHART", "DAY", "CALC", "MA", "ST"):
        text = swap(text, "SUM_" + _k, _sm.get(_k.lower(), ""))
    text = swap(text, "CITIES", pages_gen.cities_nav(base))
    text = swap(text, "DISTRICTS", pages_gen.districts_grid("bi"))
    text = swap(text, "GUIDES", guides_nav("bi"))
    text = ssr_hero(text, rate, bool(today.get("v")) and today.get("date") == date, date, data.get("days", {}))
    text = fxcard.apply(text, int(round(rate)))
    try:                                   # the downloadable rate history
        import pdf_gen
        pdf_gen.build(data["days"])
    except Exception as e:                 # reportlab missing: keep the PDF already committed
        print("history PDF skipped:", e)
    changed = write_if_changed(path, text)
    mltext = ml_copy(text, base, rate, date, updated)
    if mltext:                              # the prerendered change note, in Malayalam
        mltext = re.sub(r'(<small id="r30c">)([^<]*) vs previous day<', r'\1\2 (തലേ ദിവസത്തെ അപേക്ഷിച്ച്)<', mltext)
        mltext = mltext.replace('<small id="r30c">No change since yesterday<', '<small id="r30c">ഇന്നലെ മുതൽ മാറ്റമില്ല<')
    if mltext:
        os.makedirs(os.path.join(ROOT, "ml"), exist_ok=True)
        changed |= write_if_changed(os.path.join(ROOT, "ml", "index.html"), mltext)
    for rel, content in pages_gen.all_pages(base, rate, date, updated, data.get("days", {})).items():
        full = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        changed |= write_if_changed(full, covers.apply(rel, linkboost.block(rel, content)))
    changed |= write_if_changed(os.path.join(ROOT, history_gen.SLUG), history_gen.build(base, rate, date, updated, data.get("days", {})))
    changed |= write_if_changed(os.path.join(ROOT, history_gen.CSV), history_gen.csv(data.get("days", {})))
    for rel, content in month_gen.all_pages(base, rate, date, updated, data.get("days", {})).items():
        changed |= write_if_changed(os.path.join(ROOT, rel), covers.apply(rel, linkboost.block(rel, content)))
    try:
        with open(os.path.join(ROOT, "global.json"), encoding="utf-8") as f:
            gdata = json.load(f)
    except (OSError, ValueError):
        gdata = {}
    extra_gen.DATA = data
    extra = extra_gen.all_pages(base, rate, date, updated, data.get("days", {}), gdata)
    extra.update(guides_gen.all_pages(base, rate, date, updated, data.get("days", {})))
    extra.update(guides_ml_gen.all_pages(base, rate, date, updated))
    extra.update(qa_gen.all_pages(base, rate, date, updated, data.get("days", {})))
    extra.update(qa_ml_gen.all_pages(base, rate, date, updated, data.get("days", {})))
    extra.update(month_ml_gen.all_pages(base, rate, date, updated, data.get("days", {})))
    extra.update(gulf_gen.all_pages(base, rate, date, updated, gdata))
    extra.update(gulf_country_gen.all_pages(base, rate, date, updated, gdata))
    for rel, content in extra.items():
        changed |= write_if_changed(os.path.join(ROOT, rel), covers.apply(rel, linkboost.block(rel, content)))
    os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
    for rel, content in blog_gen.all_pages(base, rate, date, updated, data.get("days", {}), gdata).items():
        changed |= write_if_changed(os.path.join(ROOT, rel), content)
    changed |= write_if_changed(os.path.join(ROOT, "sitemap.xml"),
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        f"  <url>\n    <loc>{base}</loc>\n    <lastmod>{updated}</lastmod>\n"
        f"    <changefreq>daily</changefreq>\n    <priority>1.0</priority>\n    <image:image><image:loc>{base}img/rate-kerala.jpg</image:loc><image:title>Kerala gold rate today</image:title></image:image>\n  </url>\n"
        + "".join(f"  <url>\n    <loc>{base}{n}</loc>\n    <changefreq>yearly</changefreq>\n    <priority>0.3</priority>\n  </url>\n"
                  for n in INFO_PAGES if os.path.exists(os.path.join(ROOT, n)))
        + "".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{updated}</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n{_img_tag(base, u)}  </url>\n"
                  for u in pages_gen.page_urls(base) + [base + history_gen.SLUG] + month_gen.page_urls(base, data.get("days", {})) + [base + s for s in extra])
        + blog_gen.sitemap_xml(base)
        + "</urlset>\n")
    changed |= info_pages(base)
    changed |= write_if_changed(os.path.join(ROOT, "robots.txt"),
        f"User-agent: *\nAllow: /\nContent-Signal: search=yes, ai-input=yes, ai-train=no\n\nSitemap: {base}sitemap.xml\n")
    changed |= write_if_changed(os.path.join(ROOT, "llms.txt"), llms_txt(base, data.get("days", {})))
    # pages written by hand (about, privacy, contact and the like) get the same tag
    for folder in ("", "ml", "blog"):
        d_ = os.path.join(ROOT, folder)
        for name in sorted(os.listdir(d_)):
            if name.endswith(".html"):
                p_ = os.path.join(d_, name)
                with open(p_, encoding="utf-8") as f:
                    old_ = f.read()
                new_ = pagefx.tag(os.path.relpath(p_, ROOT), old_)
                if new_ != old_:
                    with open(p_, "w", encoding="utf-8") as f:
                        f.write(new_)
                    changed = True
    try:                                   # pictures for search results; never block a rate update
        import image_seo
        image_seo.apply(data["days"])
    except Exception as e:
        print("image step skipped:", e)
    return changed


if __name__ == "__main__":
    print("updated" if refresh() else "already up to date")
