"""Original buying guides for Kerala gold shoppers, built with today's real rate so the worked examples stay current.
guide-* pages plus the hub gold-guides.html. Plain facts only: nothing here is invented data."""
import html
import json

import extra_gen as eg
import pages_gen as pg

HUB = "gold-guides.html"
G1 = "guide-how-kerala-gold-rate-is-decided.html"
G2 = "guide-gold-jewellery-price-calculation-kerala.html"
G3 = "guide-22k-916-vs-24k-vs-18k-gold-kerala.html"
PUBLISHED = "2026-12-04"
ORG = {"@type": "Organization", "name": "Kerala Gold Rate", "url": "https://keralagoldrates.in/"}


def esc(s):
    return html.escape(s, quote=True)


def _article(base, slug, title, desc, updated):
    return {"@type": "Article", "@id": base + slug + "#article", "headline": title, "description": desc,
            "datePublished": PUBLISHED, "dateModified": updated, "inLanguage": "en-IN", "author": ORG, "publisher": ORG,
            "mainEntityOfPage": base + slug, "image": base + "og-image.png"}


def _more(cur):
    items = [(G1, "How Kerala's gold rate is decided every day"), (G2, "How to calculate gold jewellery price in Kerala"),
             (G3, "22K, 916, 24K and 18K gold: which to buy")]
    li = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items if h != cur)
    return (f'<h2>More gold guides</h2><ul class="list">{li}</ul>'
            f'<p class="small">Live numbers: <a href="./">Kerala gold rate today</a> · <a href="gold-rate-history.html">rate history</a> · '
            f'<a href="gold-rate-dubai-vs-kerala.html">Dubai vs Kerala</a>. Not financial advice; rates are indicative.</p>')


def g1(base, rate, date, updated):
    title = "How Kerala's Gold Rate Is Decided Every Day"
    desc = ("Why Kerala has one morning gold rate, who announces it, what moves it, and why your jeweller's bill can differ "
            "from the rate you see online. Plain guide for buyers.")
    faqs = [
        ("Who announces the gold rate in Kerala?",
         "Most Kerala jewellers follow the board rate announced each morning by the state's gold merchants' association (AKGSMA). "
         "Individual shops can follow it closely, but a shop is free to quote its own price."),
        ("Why does the rate change from day to day?",
         "The base is the international gold price in US dollars, converted to rupees at the day's exchange rate. Import duty, local taxes and "
         "demand are added on top, so a move in the dollar price or in the rupee changes the Kerala rate."),
        ("Can the rate change during the day?",
         "Yes. The morning board rate is the reference, but when the international price moves a lot the association can revise it later in the day."),
        ("Is the Kerala rate the same as the rate in other states?",
         "It is usually close but not identical, because each state's market follows its own board and local demand."),
        ("Is the online rate the price I will pay?",
         "No. The rate is for the gold alone. Making charges, GST, and any stone or wastage deduction are added in the jewellery bill."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › <a href="{HUB}">Gold guides</a> › How the rate is decided</p>
<h1>How Kerala's Gold Rate Is Decided Every Day</h1>
<p class="lead">Kerala does not have a stock-market gold price. Every morning the gold merchants' association announces one board rate for 22K gold, and most shops follow it. On {esc(pg.dlabel(date, 'en'))} the latest rate is ₹{pg.inr(rate)} per gram, or ₹{pg.inr(rate * 8)} per pavan.</p>
{pg.stamp_html(updated, "en")}

<h2>The short version</h2>
<ul class="list"><li>The board announces a rate for 22K (916) gold, usually in the morning.</li>
<li>The starting point is the international gold price in US dollars, converted at the day's dollar-rupee rate.</li>
<li>Import duty, taxes and local demand sit on top of that, which is why Kerala's price is not the same as the global price in rupees.</li>
<li>Your jeweller's bill adds making charges and GST to this rate.</li></ul>

<h2>What goes into the daily rate</h2>
<h3>1. The international price</h3>
<p>Gold trades worldwide in US dollars per troy ounce (about 31.1 grams). When that price rises or falls overnight, the Kerala rate follows the next morning. This is the biggest reason the rate moves.</p>
<h3>2. The dollar-rupee exchange rate</h3>
<p>Because gold is priced in dollars, a weaker rupee makes gold costlier in India even when the dollar price has not changed. A stronger rupee does the opposite.</p>
<h3>3. Import duty and taxes</h3>
<p>India imports most of its gold. Customs duty is set by the Union Budget and can change; when it does, the rate in every state moves the same day. Check the current duty before you read too much into a sudden jump.</p>
<h3>4. Local demand and the board's call</h3>
<p>The association looks at all of the above and at what dealers are paying, then announces one number so that shops across the state work from the same reference. This is why you see the same rate on many shop boards.</p>

<h2>Board rate versus your jeweller's price</h2>
<p>The board rate is for the gold alone. A real bill also has a making charge (often a percentage of the gold value), GST, and sometimes a deduction for stones or wastage. As an example at today's rate, one pavan of plain 22K gold is worth ₹{pg.inr(rate * 8)}; with a 10% making charge and 3% GST the bill comes to about ₹{pg.inr(pg.bill(rate, 8)[1])}. Our <a href="{G2}">jewellery price guide</a> shows the working.</p>

<h2>Why the rate sometimes changes in the afternoon</h2>
<p>If the international price moves sharply after the morning announcement, the association may revise the rate. That is why this site records the morning rate as the day's headline figure and notes later revisions separately. Compare the same time of day when you look at trends: see the <a href="gold-rate-history.html">Kerala gold rate history</a>.</p>

<h2>Practical tips for buyers</h2>
<ul class="list"><li>Ask the shop which rate it is using and whether the making charge is on the gold value or per gram.</li>
<li>Buy against the day's printed rate and keep the invoice, which should show the hallmark (BIS logo, purity and the 6-character HUID).</li>
<li>If the rate has just jumped, check whether the dollar price or the rupee moved, rather than assuming a shop is charging extra.</li></ul>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
{_more(G1)}"""
    return eg._page(base, G1, title, desc, updated, [node, _article(base, G1, title, desc, updated)], "How Kerala's gold rate is decided", main)


def g2(base, rate, date, updated):
    title = "Gold Jewellery Price in Kerala: Formula and Example"
    desc = ("Step-by-step formula for the price of gold jewellery in Kerala: gold value, making charge and GST, with a worked example "
            "at today's rate and a table for 1 to 10 pavan.")
    rows = []
    for pav in (1, 2, 4, 5, 8, 10):
        gold, total = pg.bill(rate, pav * 8)
        rows.append(f"<tr><td>{pav} pavan ({pav * 8} g)</td><td>₹{pg.inr(gold)}</td><td>₹{pg.inr(gold * pg.MAKING)}</td><td>₹{pg.inr(total)}</td></tr>")
    table = eg._table(rows, ["Weight", "Gold value", "Making charge (10%)", "Bill with 3% GST"], "sm m")
    g8, t8 = pg.bill(rate, 8)
    mk = g8 * pg.MAKING
    gst = (g8 + mk) * pg.GST
    faqs = [
        ("What is the formula for the price of gold jewellery?",
         "Gold value = weight in grams × the day's 22K rate. Add the making charge (a percentage of the gold value or a fixed amount per gram), then GST on the total of the two."),
        ("How much is the making charge in Kerala?",
         "It varies by shop and design: plain chains and coins are usually low, while heavy or machine-made antique designs cost more. It is negotiable, so ask for it in writing before you decide."),
        ("How much GST is charged on gold jewellery?",
         "The usual bill adds 3% GST on the gold value plus making charge. Always check the GST line on your own invoice."),
        ("Are stones and wastage included?",
         "No. If the piece has stones, the stone weight is deducted from the gold weight and the stones are priced separately. Some shops also charge for wastage; ask whether it is included in the making charge."),
        ("Do I get the same value when I sell old gold?",
         "No. Shops pay for the pure gold content at the day's rate, usually after deducting for purity checks and sometimes a small percentage. The making charge and GST you paid are not refunded."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › <a href="{HUB}">Gold guides</a> › Jewellery price calculation</p>
<h1>How to Calculate Gold Jewellery Price in Kerala</h1>
<p class="lead">The price on a jewellery bill is not the gold rate times the weight. It is the gold value, plus a making charge, plus GST. At the {esc(pg.dlabel(date, 'en'))} rate of ₹{pg.inr(rate)} per gram, a one-pavan (8 g) ornament with a 10% making charge costs about ₹{pg.inr(pg.bill(rate, 8)[1])}.</p>
{pg.stamp_html(updated, "en")}

<h2>The formula</h2>
<p><strong>Bill = (weight × 22K rate + making charge) + 3% GST</strong></p>
<ol class="list"><li><strong>Gold value:</strong> weight in grams × today's 22K rate per gram.</li>
<li><strong>Making charge:</strong> a percentage of the gold value, or a fixed rupee amount per gram. Shops state it differently, so convert both to the same basis before you compare.</li>
<li><strong>GST:</strong> 3% on gold value plus making charge in the usual bill.</li>
<li><strong>Stones or wastage:</strong> if present, they are added or deducted as shown on the invoice.</li></ol>

<h2>Worked example at today's rate</h2>
<p>Take a 22K chain of 8 grams (1 pavan) at ₹{pg.inr(rate)} per gram.</p>
<ul class="list"><li>Gold value: 8 × ₹{pg.inr(rate)} = <strong>₹{pg.inr(g8)}</strong></li>
<li>Making charge at 10%: <strong>₹{pg.inr(mk)}</strong></li>
<li>GST at 3% on (₹{pg.inr(g8)} + ₹{pg.inr(mk)}): <strong>₹{pg.inr(gst)}</strong></li>
<li>Total bill: <strong>₹{pg.inr(t8)}</strong></li></ul>

<h2>1 to 10 pavan at a glance</h2>
{table}
<p class="small">Example with a 10% making charge and 3% GST at the {esc(pg.dlabel(date, 'en'))} rate of ₹{pg.inr(rate)} per gram. Your shop's making charge decides the real figure.</p>

<h2>How to pay less, honestly</h2>
<ul class="list"><li><strong>Negotiate the making charge,</strong> not the gold rate. The rate is the same for everyone that morning; the making charge is where shops differ.</li>
<li><strong>Compare shops on the same basis.</strong> A "₹450 per gram" charge and an "8%" charge are only comparable once you work out both on your weight.</li>
<li><strong>Prefer simple designs</strong> for investment. Heavy craftsmanship adds a making charge you will not recover when you sell.</li>
<li><strong>Check the hallmark:</strong> BIS mark, purity (for example 22K916) and the 6-character HUID. Keep the invoice.</li></ul>
<div class="box"><a class="btn" href="./#s-calc">Use the bill calculator</a><p class="small">The home page calculates any weight with your own making charge.</p></div>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
{_more(G2)}"""
    return eg._page(base, G2, title, desc, updated, [node, _article(base, G2, title, desc, updated)], "Gold jewellery price calculation", main)


def g3(base, rate, date, updated):
    title = "22K, 916, 24K and 18K Gold in Kerala: Which Should You Buy?"
    desc = ("22K 916 and 24K gold explained: purity, price per gram and per pavan at today's rate, and which karat suits jewellery, coins and "
            "diamond sets in Kerala.")
    ks = [(24, "99.9% (999)", "Coins, bars, investment"), (22, "91.6% (916)", "Jewellery: chains, bangles, necklaces"),
          (18, "75% (750)", "Diamond and studded jewellery"), (14, "58.5% (585)", "Light everyday pieces")]
    rows = []
    for k, pur, use in ks:
        r = rate * k / 22
        rows.append(f"<tr><td>{k}K</td><td>{pur}</td><td>₹{pg.inr(r)}</td><td>₹{pg.inr(r * 8)}</td><td>{use}</td></tr>")
    table = eg._table(rows, ["Karat", "Purity", "Per gram", "Per pavan", "Usually used for"], "sm m")
    faqs = [
        ("What does 916 mean on gold?",
         "916 is the purity mark for 22 karat gold: 91.6% pure gold, the rest mostly copper or silver for strength. It is the standard for jewellery in Kerala."),
        ("Is 24K gold better than 22K?",
         "24K is purer but too soft for most jewellery, so it is sold as coins and bars. 22K is harder and holds its shape, which is why bangles and chains are made in it."),
        ("Which gold gives the best resale value?",
         "Pure gold content decides what you get back. A 22K ornament is bought back on its 22K content at the day's rate, usually after deducting for the purity check. Coins and bars carry no making charge, so they lose less on resale."),
        ("How can I check purity?",
         "Look for the BIS hallmark with the purity (for example 22K916) and the 6-character HUID, and keep the invoice. Any jeweller can verify a hallmarked piece."),
        ("How is the 24K and 18K rate worked out from the 22K rate?",
         f"Multiply by the purity ratio. 24K = 22K rate × 24 ÷ 22 and 18K = 22K rate × 18 ÷ 22. At ₹{pg.inr(rate)} for 22K, that gives about ₹{pg.inr(rate * 24 / 22)} for 24K and ₹{pg.inr(rate * 18 / 22)} for 18K."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › <a href="{HUB}">Gold guides</a> › 22K, 916, 24K and 18K</p>
<h1>22K, 916, 24K and 18K Gold in Kerala: Which Should You Buy?</h1>
<p class="lead">For jewellery in Kerala, buy 22K (916). For coins and bars, buy 24K. For diamond and stone-studded sets, 18K is common. On {esc(pg.dlabel(date, 'en'))}, 22K gold is ₹{pg.inr(rate)} per gram (₹{pg.inr(rate * 8)} per pavan).</p>
{pg.stamp_html(updated, "en")}

<h2>Price by karat today</h2>
{table}
<p class="small">The 24K, 18K and 14K prices are worked out from the {esc(pg.dlabel(date, 'en'))} 22K rate by purity. Making charges and GST are extra.</p>

<h2>What the numbers mean</h2>
<p>Karat is a count of parts out of 24. 24K is 24 parts of gold in 24, so it is almost pure. 22K is 22 parts gold and 2 parts other metal, which is the 91.6% in "916". 18K is 18 parts gold, which is 75%.</p>

<h2>Which one to choose</h2>
<h3>22K (916) for jewellery</h3>
<p>The standard for Kerala bangles, chains and bridal sets. It is rich in colour yet hard enough to wear daily. This is the rate quoted on the board every morning.</p>
<h3>24K for coins and bars</h3>
<p>Nearly pure and sold with little or no making charge, so more of your money goes into gold itself. It is the usual choice for saving, not for wearing.</p>
<h3>18K for diamond and studded pieces</h3>
<p>The extra alloy makes it strong enough to hold stones securely, and it costs less per gram. Remember that you pay for 18K at the 18K rate, not the 22K rate.</p>

<h2>Check before you pay</h2>
<ul class="list"><li>Look for the BIS hallmark, the purity (22K916, 18K750) and the 6-character HUID on every piece.</li>
<li>Make sure the bill states the karat and the rate used.</li>
<li>For gold you plan to resell, ask the shop's buy-back terms first.</li></ul>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
{_more(G3)}"""
    return eg._page(base, G3, title, desc, updated, [node, _article(base, G3, title, desc, updated)], "22K, 916, 24K and 18K gold", main)


def hub(base, rate, date, updated):
    title = "Kerala Gold Buying Guides: Rate, Price Calculation and Purity"
    desc = "Plain guides for Kerala gold buyers: how the daily rate is decided, how to work out a jewellery bill, and 22K versus 24K versus 18K."
    cards = [(G1, "How Kerala's gold rate is decided every day", "Who announces the rate, what moves it and why your bill differs."),
             (G2, "How to calculate gold jewellery price in Kerala", "Formula, a worked example at today's rate and a 1 to 10 pavan table."),
             (G3, "22K, 916, 24K and 18K gold: which to buy", "Purity, price by karat today and what each is best for.")]
    li = "".join(f'<li><a href="{h}"><strong>{t}</strong></a><br><span class="small">{d}</span></li>' for h, t, d in cards)
    main = f"""<p class="crumb"><a href="./">Home</a> › Gold guides</p>
<h1>Kerala Gold Buying Guides</h1>
<p class="lead">Short, plain guides written for people buying gold in Kerala. Worked examples use today's rate: ₹{pg.inr(rate)} per gram for 22K, ₹{pg.inr(rate * 8)} per pavan ({esc(pg.dlabel(date, 'en'))}).</p>
{pg.stamp_html(updated, "en")}
<ul class="list">{li}</ul>
<h2>Before you buy gold in Kerala</h2>
<p>A few checks save more money than waiting for the rate to move. They apply in any Kerala city, because the daily rate is the same everywhere in the state.</p>
<ul>
<li><strong>Check the day's rate first.</strong> Compare the shop's 22K rate with the rate on this site. A shop that quotes a higher rate than the board rate is adding a margin somewhere.</li>
<li><strong>Ask for the making charge in writing.</strong> It is usually a percentage of the gold value, and it is the part that differs most from shop to shop. Plain chains and bangles are cheaper than machine-cut or stone-studded designs.</li>
<li><strong>Look for the hallmark.</strong> BIS-hallmarked jewellery carries a purity mark (916 for 22K) and a 6-character HUID code. Ask the jeweller to show it on the piece and on the bill.</li>
<li><strong>Add GST to your budget.</strong> GST of 3% applies to the gold value and the making charge together, so the bill is higher than the rate times the weight.</li>
<li><strong>Know the exchange and buy-back terms.</strong> Ask what the shop pays for old gold and whether it deducts anything for wastage or stones.</li>
<li><strong>Keep the bill.</strong> You need it for exchange, insurance and any later resale.</li>
</ul>
<h2>Which guide to read first</h2>
<p>If you only want to know why the rate changes each day, start with the board-rate guide. If you are about to visit a jeweller, read the price calculation guide and work out your own bill before you go. If you are choosing between a coin, a bar and jewellery, the purity guide explains 22K, 916, 24K and 18K.</p>
<p class="small">See also <a href="./">today's Kerala gold rate</a>, <a href="gold-rate-history.html">rate history</a> and <a href="gold-rate-dubai-vs-kerala.html">Dubai vs Kerala</a>.</p>"""
    node = {"@type": "CollectionPage", "@id": base + HUB + "#collection", "name": title, "description": desc, "url": base + HUB}
    return eg._page(base, HUB, title, desc, updated, [node], "Gold guides", main)


def all_pages(base, rate, date, updated):
    return {HUB: hub(base, rate, date, updated), G1: g1(base, rate, date, updated),
            G2: g2(base, rate, date, updated), G3: g3(base, rate, date, updated)}
