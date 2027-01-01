"""Question landing pages built from real saved rates (data.json). One page per distinct search intent:
  gold-rate-1-gram-22k-today.html           "how much is 1 gram of 22 karat / 22 carat / 22K gold today (Kerala, India)"
  will-gold-rate-increase-in-kerala.html    "will the gold rate increase in Kerala" - what the recent data shows, no forecast
Every number comes from the rate history; nothing is invented."""
import html
import ratecalc as rc
from datetime import date as _date, timedelta

import extra_gen as eg
import guides_gen as gg
import pages_gen as pg

GRAM = "gold-rate-1-gram-22k-today.html"
WILL = "will-gold-rate-increase-in-kerala.html"
PUBLISHED = "2026-12-09"


def esc(s):
    return html.escape(s, quote=True)


def _signed(n):
    n = round(n)
    return "unchanged" if n == 0 else ("up" if n > 0 else "down") + f" ₹{pg.inr(abs(n))}"


def _on_or_before(ds, target):
    """Latest (date, value) with date <= target, or None."""
    best = None
    for d_, v in ds:
        if d_ <= target:
            best = (d_, v)
    return best


def _article(base, slug, title, desc, updated):
    return {"@type": "Article", "@id": base + slug + "#article", "headline": title, "description": desc,
            "datePublished": PUBLISHED, "dateModified": updated, "inLanguage": "en-IN", "author": gg.ORG, "publisher": gg.ORG,
            "mainEntityOfPage": base + slug, "image": base + "og-image.png"}


# ------------------------------------------------------------------ 1 gram 22K
def gram(base, rate, date, updated, days):
    g, pv = pg.inr(rate), pg.inr(rate * 8)
    g24, g18 = pg.inr(rc.gram(rate, 24)), pg.inr(rc.gram(rate, 18))
    dl = pg.dlabel(date, "en")
    title = f"1 Gram Gold Rate Today in Kerala: Price ₹{g} (22K)"
    desc = (f"1 gram gold price in Kerala today ({dl}): 22K (916) ₹{g}, 24K ₹{g24}, 18K ₹{g18}. 1 gm to 100 g gold rate and the bill with GST.")
    ds = sorted(days.items())
    prev = [(d_, v) for d_, v in ds if d_ < date]
    chg = ""
    if prev:
        pd_, pv_ = prev[-1]
        diff = rate - pv_
        chg = (f"That is {_signed(diff)} per gram compared with {pg.dlabel(pd_, 'en')}." if round(diff) else
               f"That is unchanged compared with {pg.dlabel(pd_, 'en')}.")
    rows = ""
    for n in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 10, 20, 50, 100):
        gold, b = pg.bill(rate, n)
        lab = f"{n:g} gram" + ("" if n == 1 else "s") + (" (1 pavan)" if n == 8 else "")
        rows += f"<tr><td>{lab}</td><td>₹{pg.inr(gold)}</td><td>₹{pg.inr(b)}</td></tr>"
    pur = "".join(f"<tr><td>{k}K</td><td>₹{pg.inr(rc.gram(rate, k))}</td><td>₹{pg.inr(rc.pavan(rate, k))}</td></tr>" for k in (22, 24, 18))
    hist = ""
    last = ds[-10:][::-1]
    for i, (d_, v) in enumerate(last):
        j = len(ds) - 1 - i
        pvv = ds[j - 1][1] if j > 0 else None
        df = None if pvv is None else v - pvv
        ch = "–" if not df else ("+" if df > 0 else "−") + "₹" + pg.inr(abs(df))
        hist += f"<tr><td>{pg.dlabel(d_, 'en')}</td><td>₹{pg.inr(v)}</td><td>{ch}</td></tr>"
    b1 = pg.bill(rate, 1)[1]
    b24 = pg.bill(rc.gram(rate, 24), 1)[1]
    faqs = [
        ("What is the price of 1 gm gold in Kerala today?",
         f"On {dl}, 1 gm (1 gram) of gold in Kerala is ₹{g} for 22K, ₹{g24} for 24K and ₹{g18} for 18K. These rates are for the gold alone, before making charges and GST."),
        ("How much is 1 gram of 24K gold today?",
         f"On {dl}, 1 gram of 24K gold is ₹{g24} in Kerala, worked out from the 22K board rate. With a 10% making charge and 3% GST an example bill for 1 gram of 24K is about ₹{pg.inr(b24)}. 24K is nearly pure gold, used mostly for coins and bars."),
        ("How much is 1 gram of 22 karat gold today?",
         f"On {dl}, 1 gram of 22 karat (22K) gold is ₹{g} in Kerala for the gold alone. With a 10% making charge and 3% GST an example bill for 1 gram is about ₹{pg.inr(b1)}."),
        ("How much is 1 gram 22K gold in India today?",
         f"India has no single national rate. This page shows the Kerala board rate, which is ₹{g} per gram for 22K on {dl}. Other states follow their own daily rate, "
         "which is usually close but not identical, so check your own city before you buy."),
        ("How much is 1 gram 22 carat today?",
         f"22 carat is the same gold as 22K and 916. 1 gram is ₹{g} in Kerala on {dl}, for the gold alone."),
        ("How much is 22 gold today?",
         f"22K gold is ₹{g} per gram and ₹{pv} per pavan (8 grams) in Kerala on {dl}. The rate is for the gold alone, before making charges and GST."),
        ("Is 22K gold the same as 916 gold?",
         "Yes. 22K gold is 22 parts pure gold out of 24, which is 91.6%, and that is why jewellers mark it 916."),
        ("Why is the jewellery price higher than the 22K gram rate?",
         "The rate here is for the gold alone. A jewellery bill also has the making charge, 3% GST and sometimes a deduction for stones or wastage."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › 1 gram 22K gold rate</p>
<h1>1 Gram Gold Rate and Price in Kerala Today (22K, 24K, 18K)</h1>
<p class="lead">On {esc(dl)}, the 1 gram (1 gm) gold price in Kerala is ₹{g} for 22 karat (22K, 916). 24K is ₹{g24} and 18K is ₹{g18} per gram. 1 pavan (8 grams) of 22K is ₹{pv}. {esc(chg)}</p>
{pg.stamp_html(updated, "en")}
<p class="small"><a href="ml/{GRAM}" hreflang="ml-IN" lang="ml">മലയാളത്തിൽ വായിക്കുക</a> (read this page in Malayalam)</p>
<div class="rate-card"><div><span class="rk">22K per gram</span><span class="rv">₹{g}</span></div><div><span class="rk">22K 1 pavan (8 g)</span><span class="rv">₹{pv}</span></div></div>
<p lang="ml">ഇന്ന് 1 ഗ്രാം 22K സ്വർണത്തിന് ₹{g}. 1 പവന് ₹{pv}.</p>

<h2>1 gram gold rate in Kerala by purity: 22K, 24K and 18K</h2>
<table class="rt"><tr><th>Purity</th><th>1 gram</th><th>1 pavan (8 g)</th></tr>{pur}</table>

<h2>Gold rate by weight in Kerala: 1 gram to 100 grams (22K)</h2>
<div style="overflow-x:auto"><table class="rt"><tr><th>Weight</th><th>Gold value</th><th>Example bill</th></tr>{rows}</table></div>
<p class="small">The example bill adds a 10% making charge and 3% GST to the gold value. Your jeweller's making charge decides the real amount. See <a href="{gg.G2}">how to calculate the price</a>.</p>

<h2>1 gram gold rate in Kerala, last 10 days (22K)</h2>
<table class="rt"><tr><th>Date</th><th>1 gram (22K)</th><th>Change</th></tr>{hist}</table>
<p class="small"><a href="gold-rate-history.html">Full Kerala gold rate history since 2025</a></p>

<h2>22 karat, 22 carat, 22K and 916: the same gold</h2>
<p>All four names mean gold that is 22 parts pure out of 24, which is 91.6% pure gold. The rest is other metal, usually copper or silver, that makes jewellery hard enough to wear. 22K is the standard for Kerala jewellery. 24K is nearly pure and too soft for most designs, and 18K has less gold and a lower price. For which one to pick, read <a href="{gg.G3}">22K, 916, 24K and 18K: which to buy</a>.</p>

<h2>22K gold rate in India</h2>
<p>There is no single gold rate for all of India. Each state or city market follows its own daily rate, so the same 22K gram can differ a little from one place to another on the same day. The rate on this page is the Kerala board rate announced each morning by the All Kerala Gold &amp; Silver Merchants Association (AKGSMA), and most Kerala jewellers follow it. For how it is decided, read <a href="{gg.G1}">how Kerala's gold rate is decided every day</a>.</p>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
<h2>More</h2>
<ul class="list"><li><a href="./">Kerala gold rate today</a></li><li><a href="{gg.PAVAN}">1 pavan gold rate today</a></li><li><a href="{WILL}">Will the gold rate increase in Kerala?</a></li><li><a href="gold-rate-kochi.html">Gold rate in Kochi</a></li><li><a href="{gg.HUB}">Gold buying guides</a></li></ul>
<p class="small">Rates are indicative and not financial advice.</p>"""
    return eg._page(base, GRAM, title, desc, updated, [_article(base, GRAM, title, desc, updated), node], "1 gram 22K gold rate", main, alt=base + "ml/" + GRAM)


# ------------------------------------------------------------------ will it increase
def will(base, rate, date, updated, days):
    ds = sorted(days.items())
    if len(ds) < 100:
        return None
    dl = pg.dlabel(date, "en")
    pv = pg.inr(rate * 8)
    d0 = _date.fromisoformat(date)
    ref = {}
    for n in (7, 30, 90):
        r = _on_or_before(ds, (d0 - timedelta(days=n)).isoformat())
        ref[n] = r
    last30 = [(d_, v) for d_, v in ds if d_ > (d0 - timedelta(days=30)).isoformat()]
    hi30 = max(last30, key=lambda x: (x[1], x[0]))
    lo30 = min(last30, key=lambda x: (x[1], x[0]))
    moves = []
    for i in range(1, len(last30)):
        moves.append((last30[i][0], last30[i][1] - last30[i - 1][1]))
    ups = sum(1 for _, m in moves if m > 0)
    downs = sum(1 for _, m in moves if m < 0)
    flat = len(moves) - ups - downs
    avg = sum(abs(m) for _, m in moves) / len(moves) * 8 if moves else 0
    big_up = max(moves, key=lambda x: x[1]) if moves else None
    big_dn = min(moves, key=lambda x: x[1]) if moves else None
    rec_d, rec_v = max(ds, key=lambda x: (x[1], x[0]))
    off = (rate - rec_v) / rec_v * 100
    span = hi30[1] - lo30[1]
    pos = round((rate - lo30[1]) / span * 100) if span else 50
    month_year = f"{pg.MONTHS['en'][d0.month - 1]} {d0.year}"
    r30 = ref[30]
    tr30 = ""
    if r30:
        tr30 = f"{eg._pct(rate, r30[1])} in 30 days"
    title = f"Will the Gold Rate Increase in Kerala? Data ({month_year})"
    desc = (f"Will the Kerala gold rate increase? 22K gold is ₹{pg.inr(rate)} per gram today ({dl})" + (f", {tr30}" if tr30 else "") +
            f". Last 7, 30, 90 days and what moves it.")

    def trow(n, label):
        r = ref[n]
        if not r:
            return ""
        diff = (rate - r[1]) * 8
        sign = "+" if diff > 0 else "−" if diff < 0 else ""
        amt = "–" if not round(diff) else f"{sign}₹{pg.inr(abs(diff))}"
        return f"<tr><td>{label} ({pg.dlabel(r[0], 'en')})</td><td>₹{pg.inr(r[1] * 8)}</td><td>{amt}</td><td>{eg._pct(rate, r[1])}</td></tr>"

    rows = trow(7, "7 days ago") + trow(30, "30 days ago") + trow(90, "90 days ago")
    # weekly view for the last 8 weeks
    wk = ""
    for k in range(0, 8):
        t = (d0 - timedelta(days=7 * k)).isoformat()
        r = _on_or_before(ds, t)
        if r:
            wk += f"<tr><td>{pg.dlabel(r[0], 'en')}</td><td>₹{pg.inr(r[1] * 8)}</td></tr>"
    if r30:
        dirn = "higher" if rate > r30[1] else "lower" if rate < r30[1] else "the same"
        sum30 = (f"Over the last 30 days the Kerala 1 pavan rate has gone from ₹{pg.inr(r30[1] * 8)} to ₹{pv}, which is {dirn} by "
                 f"{eg._pct(rate, r30[1]).lstrip('+').lstrip('−')}." if dirn != "the same" else
                 f"Over the last 30 days the Kerala 1 pavan rate is unchanged at ₹{pv}.")
    else:
        sum30 = ""
    lead = (f"Nobody can say for certain whether the Kerala gold rate will go up, because it follows the world gold price, the rupee and demand. "
            f"What we can show is what it has been doing. On {dl}, 1 pavan (8 grams) of 22K gold is ₹{pv}. {sum30}")
    faqs = [
        ("Is gold rate will increase in Kerala?",
         f"Nobody can predict it with certainty. The Kerala rate follows the international gold price, the dollar-rupee rate, import duty and local demand. "
         f"On {dl} 1 pavan of 22K gold is ₹{pv}, and over the last 30 days it rose on {ups} days and fell on {downs}."),
        ("Will the gold rate increase tomorrow in Kerala?",
         "The Kerala board rate for each day is announced in the morning, so tomorrow's rate cannot be known today. "
         "This site shows the new rate as soon as it is announced."),
        ("How much does the Kerala gold rate change in a day?",
         f"In the last 30 days the 1 pavan rate moved by about ₹{pg.inr(avg)} on an average day. "
         + (f"The biggest one-day rise was ₹{pg.inr(big_up[1] * 8)} on {pg.dlabel(big_up[0], 'en')} and the biggest fall was ₹{pg.inr(abs(big_dn[1]) * 8)} on {pg.dlabel(big_dn[0], 'en')}." if big_up and big_dn and big_up[1] > 0 and big_dn[1] < 0 else "")),
        ("Is it a good time to buy gold in Kerala?",
         "That depends on why you are buying. For a wedding with a fixed date, many families buy in parts to spread the price risk. "
         "Rates are indicative, and this is not financial advice."),
        ("What is the highest gold rate in Kerala so far?",
         f"In our saved history the highest 1 pavan rate is ₹{pg.inr(rec_v * 8)} on {pg.dlabel(rec_d, 'en')}. Today's rate is {abs(off):.1f}% {'below' if off < 0 else 'above'} that."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › Will the gold rate increase?</p>
<h1>Will the Gold Rate Increase in Kerala?</h1>
<p class="lead">{esc(lead)}</p>
{pg.stamp_html(updated, "en")}
<p class="small"><a href="ml/{WILL}" hreflang="ml-IN" lang="ml">മലയാളത്തിൽ വായിക്കുക</a> (read this page in Malayalam)</p>
<div class="rate-card"><div><span class="rk">22K 1 pavan today</span><span class="rv">₹{pv}</span></div><div><span class="rk">Vs 30 days ago</span><span class="rv">{esc(eg._pct(rate, r30[1])) if r30 else '–'}</span></div></div>

<h2>How the rate has moved</h2>
<div style="overflow-x:auto"><table class="rt"><tr><th>Compared with</th><th>1 pavan then</th><th>Change</th><th>%</th></tr>{rows}</table></div>

<h2>The last 30 days in numbers</h2>
<ul class="list">
<li>Highest: ₹{pg.inr(hi30[1] * 8)} on {pg.dlabel(hi30[0], 'en')}. Lowest: ₹{pg.inr(lo30[1] * 8)} on {pg.dlabel(lo30[0], 'en')}.</li>
<li>Today sits {pos}% of the way up between the 30-day low and high.</li>
<li>The rate went up on {ups} days, down on {downs} days and stayed the same on {flat} days (weekends and holidays repeat the last rate).</li>
<li>An average day moved the 1 pavan price by about ₹{pg.inr(avg)}.</li>
<li>The highest 1 pavan rate in our history is ₹{pg.inr(rec_v * 8)} ({pg.dlabel(rec_d, 'en')}). Today is {abs(off):.1f}% {'below' if off < 0 else 'above'} it.</li>
</ul>

<h2>1 pavan rate, week by week</h2>
<table class="rt"><tr><th>Date</th><th>1 pavan (22K)</th></tr>{wk}</table>
<p class="small"><a href="gold-rate-history.html">Full history and chart</a> · <a href="highest-gold-rate-kerala.html">Highest gold rate in Kerala</a></p>

<h2>What makes the Kerala rate go up or down</h2>
<ul class="list">
<li><strong>The world gold price.</strong> Kerala's rate starts from the international price in US dollars. <a href="{gg.G5}">From London to Kerala</a> explains the steps.</li>
<li><strong>The rupee.</strong> If the rupee weakens against the dollar, gold costs more in rupees even when the dollar price is flat.</li>
<li><strong>Duty and taxes.</strong> Import duty is added to the base price, so a change in duty moves the rate.</li>
<li><strong>Demand.</strong> Wedding and festival seasons add buying. <a href="{gg.G6}">Does demand move the rate?</a></li>
<li><strong>The daily board decision.</strong> The merchants' association announces the rate each morning. <a href="{gg.G1}">How it is decided</a>.</li>
</ul>
<p>The page shows what has already happened. It is not a forecast, and past movement does not tell you what the rate will do next. For a plain-language read of today's price, see the Purchasing guide on the <a href="./">home page</a>.</p>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
<h2>More</h2>
<ul class="list"><li><a href="./">Kerala gold rate today</a></li><li><a href="{gg.PAVAN}">1 pavan gold rate today</a></li><li><a href="{GRAM}">1 gram 22K gold rate today</a></li><li><a href="{gg.HUB}">Gold buying guides</a></li></ul>
<p class="small">Rates are indicative and not financial advice.</p>"""
    return eg._page(base, WILL, title, desc, updated, [_article(base, WILL, title, desc, updated), node], "Will the gold rate increase?", main, alt=base + "ml/" + WILL)


def stats(ds, rate, date):
    """Numbers for the outlook page (shared by the English and Malayalam versions)."""
    d0 = _date.fromisoformat(date)
    ref = {n: _on_or_before(ds, (d0 - timedelta(days=n)).isoformat()) for n in (7, 30, 90)}
    last30 = [(d_, v) for d_, v in ds if d_ > (d0 - timedelta(days=30)).isoformat()]
    moves = [(last30[i][0], last30[i][1] - last30[i - 1][1]) for i in range(1, len(last30))]
    hi30 = max(last30, key=lambda x: (x[1], x[0]))
    lo30 = min(last30, key=lambda x: (x[1], x[0]))
    ups = sum(1 for _, m in moves if m > 0)
    downs = sum(1 for _, m in moves if m < 0)
    rec_d, rec_v = max(ds, key=lambda x: (x[1], x[0]))
    span = hi30[1] - lo30[1]
    weeks = [r for r in (_on_or_before(ds, (d0 - timedelta(days=7 * k)).isoformat()) for k in range(8)) if r]
    return {"ref": ref, "hi30": hi30, "lo30": lo30, "ups": ups, "downs": downs, "flat": len(moves) - ups - downs,
            "avg": sum(abs(m) for _, m in moves) / len(moves) * 8 if moves else 0,
            "big_up": max(moves, key=lambda x: x[1]) if moves else None, "big_dn": min(moves, key=lambda x: x[1]) if moves else None,
            "rec_d": rec_d, "rec_v": rec_v, "off": (rate - rec_v) / rec_v * 100,
            "pos": round((rate - lo30[1]) / span * 100) if span else 50, "weeks": weeks}


def all_pages(base, rate, date, updated, days=None):
    days = days or {}
    out = {GRAM: gram(base, rate, date, updated, days)}
    w = will(base, rate, date, updated, days)
    if w:
        out[WILL] = w
    return out
