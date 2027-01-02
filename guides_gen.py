"""Original buying guides for Kerala gold shoppers, built with today's real rate so the worked examples stay current.
guide-* pages plus the hub gold-guides.html. Plain facts only: nothing here is invented data."""
import html
import ratecalc as rc
import json

import blog_gen as bg
import extra_gen as eg
import pages_gen as pg

HUB = "gold-guides.html"
G1 = "guide-how-kerala-gold-rate-is-decided.html"
G2 = "guide-gold-jewellery-price-calculation-kerala.html"
G3 = "guide-22k-916-vs-24k-vs-18k-gold-kerala.html"
G4 = "guide-who-controls-gold-price-buyers-sellers.html"
G5 = "guide-world-gold-price-to-kerala-rate.html"
G6 = "guide-festival-wedding-demand-kerala-gold-rate.html"
PAVAN = "gold-rate-1-pavan-kerala.html"
PUBLISHED = "2026-12-04"
PUB = {G4: "2026-12-05", G5: "2026-12-05", G6: "2026-12-05"}
ORG = {"@type": "Organization", "name": "Kerala Gold Rate", "url": "https://keralagoldrates.in/"}


def esc(s):
    return html.escape(s, quote=True)


def _article(base, slug, title, desc, updated):
    return {"@type": "Article", "@id": base + slug + "#article", "headline": title, "description": desc,
            "datePublished": PUB.get(slug, PUBLISHED), "dateModified": updated, "inLanguage": "en-IN", "author": ORG, "publisher": ORG,
            "mainEntityOfPage": base + slug, "image": base + "og-image.png"}


def _more(cur):
    items = [(G1, "How Kerala's gold rate is decided every day"), (G2, "How to calculate gold jewellery price in Kerala"),
             (G3, "22K, 916, 24K and 18K gold: which to buy"),
             (G4, "Who controls the gold price: buyers, sellers and the market"),
             (G5, "From London to Kerala: how the world gold price becomes your rate"),
             (G6, "Festival and wedding demand: does it move Kerala gold rates?")]
    li = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items if h != cur)
    return (f'<h2>More gold guides</h2><ul class="list">{li}</ul>'
            f'<p class="small">Live numbers: <a href="./">Kerala gold rate today</a> · <a href="{PAVAN}">1 pavan gold rate</a> · <a href="gold-rate-history.html">rate history</a> · '
            f'<a href="gold-rate-dubai-vs-kerala.html">Dubai vs Kerala</a>. Not financial advice; rates are indicative.</p>'
            f'<p class="small">From the <a href="blog/">blog</a>: <a href="blog/{bg.SLUG_H}.html">BIS hallmark and HUID check</a> · '
            f'<a href="blog/{bg.SLUG_N}.html">why the rate fell in November 2026</a> · <a href="blog/{bg.SLUG_S}.html">selling old gold in Kerala</a> · <a href="blog/{bg.SLUG_M}.html">making charges in Kerala</a> · <a href="blog/{bg.SLUG_F}.html">gold rate on Onam and Akshaya Tritiya</a> · <a href="blog/{bg.SLUG_L}.html">gold loan or selling gold</a>.</p>')


def g1(base, rate, date, updated):
    title = "How Kerala's Gold Rate Is Decided Every Day"
    desc = ("Why Kerala has one morning gold rate, who announces it, what moves it, and why your jeweller's bill can differ "
            "from the rate you see online. A plain guide.")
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
<p>India imports most of its gold. Customs duty is set by the Union Budget and can change; when it does, the rate in every state moves the same day. In May 2026 the total customs duty on gold went up from 6% to 15% (10% basic duty plus a 5% agriculture cess), which lifted the rate in every state. Check the current duty before you read too much into a sudden jump. The <a href="guide-world-gold-price-to-kerala-rate.html">full chain from the world price to your rate</a> is explained in a separate guide.</p>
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
            "at today's rate and a table of weights.")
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
        r = rc.gram(rate, k)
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
        ("Where do the 24K and 18K rates come from?",
         f"24K is the 22K rate × 24 ÷ 22: at ₹{pg.inr(rate)} for 22K, about ₹{pg.inr(rc.gram(rate, 24))}. For 18K we show the AKGSMA board rate when available, today ₹{pg.inr(rc.gram(rate, 18))}; otherwise 22K × 18 ÷ 22."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › <a href="{HUB}">Gold guides</a> › 22K, 916, 24K and 18K</p>
<h1>22K, 916, 24K and 18K Gold in Kerala: Which Should You Buy?</h1>
<p class="lead">For jewellery in Kerala, buy 22K (916). For coins and bars, buy 24K. For diamond and stone-studded sets, 18K is common. On {esc(pg.dlabel(date, 'en'))}, 22K gold is ₹{pg.inr(rate)} per gram (₹{pg.inr(rate * 8)} per pavan).</p>
{pg.stamp_html(updated, "en")}

<h2>Price by karat today</h2>
{table}
<p class="small">The 24K and 14K prices are worked out from the {esc(pg.dlabel(date, 'en'))} 22K rate by purity; 18K is the AKGSMA board rate when available. Making charges and GST are extra.</p>

<h2>What the numbers mean</h2>
<p>Karat is a count of parts out of 24. 24K is 24 parts of gold in 24, so it is almost pure. 22K is 22 parts gold and 2 parts other metal, which is the 91.6% in "916". 18K is 18 parts gold, which is 75%.</p>

<h2>Which one to choose</h2>
<h3>22K (916) for jewellery</h3>
<p>The standard for Kerala bangles, chains and bridal sets. It is rich in colour yet hard enough to wear daily. This is the rate quoted on the board every morning.</p>
<h3>24K for coins and bars</h3>
<p>Nearly pure and sold with little or no making charge, so more of your money goes into gold itself. It is the usual choice for saving, not for wearing.</p>
<h3>18K for diamond and studded pieces</h3>
<p>The extra alloy makes it strong enough to hold stones securely, and it costs less per gram. Remember that you pay for 18K at the 18K rate, not the 22K rate. See the <a href="blog/18-carat-gold-rate-kerala.html">18 carat gold rate in Kerala</a>.</p>

<h2>Check before you pay</h2>
<ul class="list"><li>Look for the BIS hallmark, the purity (22K916, 18K750) and the 6-character HUID on every piece.</li>
<li>Make sure the bill states the karat and the rate used.</li>
<li>For gold you plan to resell, ask the shop's buy-back terms first.</li></ul>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
{_more(G3)}"""
    return eg._page(base, G3, title, desc, updated, [node, _article(base, G3, title, desc, updated)], "22K, 916, 24K and 18K gold", main)


SRC_WGC = '<a href="https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-q3-2026/chart-gallery" rel="noopener" target="_blank">World Gold Council, Gold Demand Trends Q3 2026</a>'
SRC_KITCO = '<a href="https://www.kitco.com/news/article/2026-11-03/gold-demand-remains-near-record-highs-central-bank-buying-surges-42-wgc" rel="noopener" target="_blank">Kitco report on the Q3 2026 figures</a>'
SRC_LBMA = '<a href="https://www.lbma.org.uk/prices-and-data/lbma-gold-price/lbma-gold-price" rel="noopener" target="_blank">LBMA Gold Price</a>'
SRC_DUTY = '<a href="https://www.khaleejtimes.com/business/markets/indian-gold-silver-futures-jump-import-tariffs-raised" rel="noopener" target="_blank">Khaleej Times on the May 2026 duty increase</a>'
SRC_IIFL = '<a href="https://www.iifl.com/blogs/gold-loan/customs-duty-on-gold-in-india-2026-current-rate-and-stack" rel="noopener" target="_blank">IIFL on customs duty and GST on gold</a>'


def g4(base, rate, date, updated):
    title = "Who Controls the Gold Price? Buyers, Sellers and the Market"
    desc = ("Nobody sets the gold price. Jewellery buyers, investors, ETFs and central banks meet mines and recycling. How it works, with Q3 2026 figures.")
    faqs = [
        ("Who sets the price of gold?",
         "No single person or country does. The price comes from trades between buyers and sellers around the world. Benchmarks such as the "
         "LBMA Gold Price, set by an electronic auction in London at 10:30 and 15:00 UK time, record where the market agreed on the price."),
        ("Can central banks control the gold price?",
         "Not on their own. Central banks are among the biggest buyers, which supports the price, and the World Gold Council estimated they bought "
         "321 tonnes in Q3 2026. But they are one group among many, and their buying does not fix a price."),
        ("Why does the gold price fall when the dollar gets stronger?",
         "Gold is priced in US dollars. When the dollar is stronger, gold costs more for buyers who hold other currencies, so some of them buy less. "
         "That is a tendency, not a rule, and other news can outweigh it."),
        ("Can a Kerala jeweller control the gold rate?",
         "No. Kerala shops follow the daily board rate, which starts from the world price. A shop can change its making charge or offer a discount, "
         "but it cannot move the rate itself."),
        ("Does high demand always push the price up?",
         "Usually, but different buyers behave differently. In Q3 2026 jewellery demand fell 17% in tonnes because prices were high, while ETF buying "
         "and central bank buying rose. The price reflects the balance of all of them."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › <a href="{HUB}">Gold guides</a> › Who controls the gold price</p>
<h1>Who Controls the Gold Price? Buyers, Sellers and the Market</h1>
<p class="lead">Nobody sets the gold price. It is the result of what buyers are willing to pay and what sellers are willing to accept, every minute of the trading day. On {esc(pg.dlabel(date, 'en'))} the Kerala rate for 22K gold is ₹{pg.inr(rate)} per gram, or ₹{pg.inr(rate * 8)} per pavan, and that number starts with this market.</p>
{pg.stamp_html(updated, "en")}

<h2>The short version</h2>
<ul class="list"><li>Gold has no ruler. Its price is found by trading, mostly in US dollars per troy ounce.</li>
<li>Four groups buy: jewellery shoppers, investors (bars, coins and ETFs), central banks and industry.</li>
<li>Two sources supply: gold dug out of mines and old gold that is recycled. Both change slowly.</li>
<li>Because supply is slow, the price moves mainly when buying or selling of existing gold changes.</li></ul>

<h2>Where the price is actually found</h2>
<p>Gold is traded around the clock in several places at once. Large dealers trade directly with each other in the over-the-counter market centred on London. Futures contracts trade on exchanges such as COMEX in New York and MCX in India. Shanghai has its own market. Because traders can move between these markets, their prices stay close to each other.</p>
<p>The best-known benchmark is the {SRC_LBMA}. It is set twice a day, at 10:30 and 15:00 UK time, by an electronic auction run by ICE Benchmark Administration. The auction is held in US dollars and the result is also published in other currencies. A benchmark does not decide the price. It records the price at which buyers and sellers in the auction were matched.</p>

<h2>Who buys gold</h2>
<p>The World Gold Council tracks demand every quarter. In Q3 2026, total demand was about 1,369 tonnes. It came from:</p>
<ul class="list"><li><strong>Jewellery:</strong> 313 tonnes, down 17% from a year earlier. India was about 100 tonnes (down 20%) and China 66 tonnes (down 22%). The value of jewellery bought rose 2% to $43 billion, so people spent more money for less gold.</li>
<li><strong>Bars and coins:</strong> 268 tonnes, down 19%. India fell 40% to 55 tonnes, while China rose 7% to 79 tonnes.</li>
<li><strong>ETFs:</strong> inflows of 211 tonnes, taking holdings to a record 4,256 tonnes. An ETF is a fund that buys real gold on behalf of investors.</li>
<li><strong>Central banks:</strong> an estimated 321 tonnes, up 42%. Reported buyers included China (63 tonnes) and Poland (40 tonnes).</li>
<li><strong>Technology:</strong> 85 tonnes, mainly electronics.</li></ul>
<p class="small">Source: {SRC_WGC} and the {SRC_KITCO}. Figures are the World Gold Council's estimates.</p>

<h2>Who sells gold</h2>
<p>The same report shows where the gold came from in Q3 2026:</p>
<ul class="list"><li><strong>Mines:</strong> 1,071 tonnes, a record for a third quarter.</li>
<li><strong>Recycling:</strong> 314 tonnes, down 8%. This is mostly old jewellery sold back to jewellers and refiners. People sell more of it when prices are high.</li>
<li><strong>Selling of existing holdings:</strong> ETFs can sell gold when investors leave, and central banks can sell reserves. In Q3 2026 ETFs were buyers, not sellers.</li></ul>
<p>A new mine takes years to open, so mining output cannot rise quickly when prices jump. That is why the price depends so much on how buyers behave.</p>

<h2>What makes buyers and sellers act</h2>
<ul class="list"><li><strong>The US dollar.</strong> Gold is priced in dollars, so a stronger dollar tends to weigh on it and a weaker dollar tends to support it.</li>
<li><strong>Interest rates.</strong> Gold pays no interest. When bank deposits and bonds pay more, holding gold looks less attractive, and the reverse is also true.</li>
<li><strong>Fear and uncertainty.</strong> War, inflation worries or trouble in banks push investors and governments towards gold as a store of value.</li>
<li><strong>The price itself.</strong> High prices make jewellery buyers wait, and make people with old gold sell. The Q3 2026 numbers show it: jewellery tonnes fell 17% while ETF and central bank buying rose.</li></ul>

<h2>What this means for a buyer in Kerala</h2>
<p>You are a price taker. The world market moves first, the Kerala board rate follows, and your jeweller works from that rate. You cannot predict the market, but you can avoid two mistakes. First, do not judge a jeweller by one day's movement in the rate, because the whole market moved. Second, compare shops on the part they control: the making charge, the offers and the final bill. The <a href="{G5}">next guide</a> follows the price from London to your jeweller step by step, and the <a href="gold-rate-history.html">rate history</a> shows how the Kerala rate has moved.</p>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
<p class="small"><a href="ml/{G4}" hreflang="ml-IN" lang="ml">മലയാളത്തിൽ വായിക്കുക</a> (read this guide in Malayalam)</p>
{_more(G4)}"""
    return eg._page(base, G4, title, desc, updated, [node, _article(base, G4, title, desc, updated)], "Who controls the gold price", main, alt=base + "ml/" + G4)


def g5(base, rate, date, updated):
    title = "From London to Kerala: World Gold Price to Your Rate"
    desc = ("How the world gold price becomes your Kerala rate: the dollar, the rupee, purity, 15% import duty, the board rate and your bill.")
    faqs = [
        ("Why is the Kerala gold rate higher than the world price in rupees?",
         "India charges customs duty on imported gold, which is 15% since May 2026 (10% basic duty plus 5% agriculture cess). That is added to the "
         "cost before the gold reaches Kerala jewellers, so the Kerala rate is higher than the dollar price converted at the exchange rate."),
        ("What happens to the Kerala rate when the rupee falls?",
         "It goes up. Gold is bought in dollars, so when it takes more rupees to buy a dollar, gold costs more in rupees even if the dollar price is unchanged."),
        ("How much did the duty change raise gold prices?",
         "Going from 6% to 15% raises the cost of imported gold by about 8.5% (1.15 divided by 1.06), before anything else changes. The exact effect on a day's "
         "retail rate also depends on the world price and the rupee."),
        ("Is GST included in the rate on this site?",
         "No. The rate is for the gold alone. GST of 3% is added on the bill, along with the making charge."),
        ("Why can two shops in Kerala have different prices?",
         "They follow the same board rate. The difference is in the making charge, offers, and deductions for stones or wastage."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › <a href="{HUB}">Gold guides</a> › World price to Kerala rate</p>
<h1>From London to Kerala: How the World Gold Price Becomes Your Rate</h1>
<p class="lead">The price you see on a Kerala jeweller's board is the end of a chain. It starts with the world price in dollars and passes through the rupee, purity, import duty and the board rate before your bill adds making charge and GST. Today's 22K rate is ₹{pg.inr(rate)} per gram on {esc(pg.dlabel(date, 'en'))}.</p>
{pg.stamp_html(updated, "en")}

<h2>The chain in six steps</h2>
<ol class="steps"><li><strong>World price.</strong> Gold is priced in US dollars per troy ounce (about 31.1 grams). Buyers and sellers around the world set it; the <a href="{G4}">previous guide</a> explains how.</li>
<li><strong>Convert to rupees and grams.</strong> The dollar price per ounce is divided by 31.1 to get dollars per gram, then multiplied by the dollar-rupee rate. A weaker rupee raises the rupee price.</li>
<li><strong>Purity.</strong> The world price is for nearly pure gold (24K, 999). Kerala jewellery is mostly 22K (916), so the rate is 22/24 of the pure-gold figure.</li>
<li><strong>Import duty.</strong> India imports most of its gold. The total customs duty has been 15% since May 2026: a 10% basic duty and a 5% agriculture cess. It was 6% before.</li>
<li><strong>The board rate.</strong> The gold merchants' association announces the day's rate for Kerala shops, based on the cost above and on dealer conditions. See <a href="{G1}">how the rate is decided</a>.</li>
<li><strong>Your bill.</strong> The jeweller adds the making charge and 3% GST. See the <a href="{G2}">price calculation guide</a>.</li></ol>
<p class="small">Sources: {SRC_DUTY} and {SRC_IIFL}. Duty and tax rules can change; check the current notification before relying on them.</p>

<h2>Why the duty matters so much</h2>
<p>Duty is charged on the imported gold, so raising it lifts the starting cost of every gram. The move from 6% to 15% raises the cost of imported gold by about 8.5% (1.15 divided by 1.06). That is why the Kerala rate jumped across the whole state in May 2026 without any change in the world price. Officials said the increase was meant to save foreign currency and slow non-essential imports. India's gold import bill was reported at about $72 billion in FY26, up 24% on the year before, even though the quantity imported fell.</p>

<h2>The rupee: the other quiet mover</h2>
<p>Dealers pay for imported gold in dollars. If the rupee weakens by 1% against the dollar, the rupee cost of the same dollar-priced gold rises by about 1%, even when the world price has not moved. So the Kerala rate can rise on a day when the dollar price of gold is flat. When you see a jump, check the dollar price and the rupee separately before drawing a conclusion.</p>

<h2>Where Kerala buyers and sellers come in</h2>
<p>Kerala has a large gold market because of weddings and festivals. Demand is strongest around wedding seasons and festivals, and weaker when prices climb quickly. The World Gold Council reported that India's jewellery demand in Q3 2026 was about 100 tonnes, down 20% from a year earlier, and that bar and coin buying fell 40% to 55 tonnes, as high prices held buyers back. When buyers hold back, shops can compete on offers and making charges rather than on the rate, and when buyers rush they have less reason to. This is a pattern, not a rule: the board rate stays the common reference.</p>

<h2>A quick way to read a big move</h2>
<ul class="list"><li>Did the dollar price of gold move overnight? That explains most daily changes.</li>
<li>Did the rupee move sharply against the dollar?</li>
<li>Was there news on import duty or a Budget announcement?</li>
<li>If none of these, compare with the <a href="gold-rate-history.html">rate history</a> and wait for the next day's board rate before you decide.</li></ul>
<p>For a comparison with the Gulf, see <a href="gold-rate-dubai-vs-kerala.html">Dubai vs Kerala gold rate</a>.</p>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
<p class="small"><a href="ml/{G5}" hreflang="ml-IN" lang="ml">മലയാളത്തിൽ വായിക്കുക</a> (read this guide in Malayalam)</p>
{_more(G5)}"""
    return eg._page(base, G5, title, desc, updated, [node, _article(base, G5, title, desc, updated)], "World price to Kerala rate", main, alt=base + "ml/" + G5)


SRC_WGC_FEST = '<a href="https://www.gold.org/goldhub/gold-focus/2026/11/india-gold-market-update-gold-demand-gets-festive-boost" rel="noopener" target="_blank">World Gold Council, India gold market update, 17 November 2026</a>'
SRC_WGC_IN = '<a href="https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-india-focus-q3-2026" rel="noopener" target="_blank">World Gold Council, Gold Demand Trends India focus, Q3 2026</a>'
SRC_WGC_AT = '<a href="https://www.gold.org/goldhub/gold-focus/2019/05/gold-shines-brighter-akshaya-tritiya" rel="noopener" target="_blank">World Gold Council, Akshaya Tritiya (2019)</a>'
SRC_ONAM = '<a href="https://www.newsbytesapp.com/news/business/kerala-gold-shops-aim-for-record-rs10000cr-onam-sales/tldr" rel="noopener" target="_blank">NewsBytes, 20 August 2026</a>'


def g6(base, rate, date, updated):
    title = "Festival and Wedding Demand: Does It Move Kerala Gold Rates?"
    desc = ("Onam, Akshaya Tritiya, Dhanteras and wedding season fill Kerala jewellers. What the data says about festival demand, the board rate and your bill.")
    b4 = pg.bill(rate, 4)[1]
    b8 = pg.bill(rate, 8)[1]
    faqs = [
        ("Does the gold rate go up during Onam and wedding season?",
         "The Kerala board rate follows the world price, the rupee and import duty, so it does not depend on a festival date. What changes in festival "
         "season is how busy shops are and what offers, making charges and exchange terms they give. Strong Indian buying can support the world price, "
         "but it is only one of several forces."),
        ("Is it cheaper to buy gold outside festival days?",
         "There is no rule. The rate on a quiet day can be higher or lower than on a festival day, because the world price decides it. What you can compare "
         "is the making charge and the offers, which shops often improve around festivals."),
        ("How much of Indian jewellery buying is exchange of old gold?",
         "The World Gold Council's November 2026 update reported that exchange of old gold made up 40% to 60% of sales at many Indian retailers during the "
         "festive season."),
        ("Why do buyers choose lighter jewellery when prices are high?",
         "A lighter piece keeps the bill lower. The World Gold Council reported that more customers bought jewellery in the 2026 festive season but the average weight "
         "per purchase fell, and that many buyers chose smaller pieces."),
        ("Which is the best day to buy gold in Kerala?",
         "Many families buy on auspicious days such as Akshaya Tritiya, and that is a tradition and a personal choice. From the market's side, nobody can say in advance "
         "which day will have the lowest price, so decide on the budget and the weight you need."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › <a href="{HUB}">Gold guides</a> › Festival and wedding demand</p>
<h1>Festival and Wedding Demand: Does It Move Kerala Gold Rates?</h1>
<p class="lead">Onam, Akshaya Tritiya, Dhanteras and the wedding season are when Kerala jewellers are busiest. It is natural to ask whether that demand pushes the rate up. The data says the picture is more mixed. On {esc(pg.dlabel(date, 'en'))} the 22K rate is ₹{pg.inr(rate)} per gram, or ₹{pg.inr(rate * 8)} per pavan.</p>
{pg.stamp_html(updated, "en")}

<h2>The short version</h2>
<ul class="list"><li>The board rate is set from the world price, the rupee and import duty, not from the festival calendar.</li>
<li>Festival and wedding season change how much people spend, which designs they choose and how shops compete with offers.</li>
<li>When prices are high, buyers choose lighter pieces and exchange old gold, so the money spent can rise while the gold bought does not.</li></ul>

<h2>What happens in a festival season</h2>
<p>The {SRC_WGC_FEST} looked at India's 2026 festive season, with Dhanteras on 6 November. Retailers reported higher footfall and sales. Their estimates put the value of demand up 15% to 25% on the year before, while the quantity of gold sold was flat to slightly higher. Prices during the festive period were well above the year before, so much of the extra spending went on higher prices and not on more gold.</p>
<p>The same update reported that more customers bought jewellery, but the average weight per purchase fell as buyers chose lighter pieces. Exchange of old gold made up 40% to 60% of sales at many retailers, and most bar and coin purchases were small, between 0.5 g and 5 g.</p>

<h2>What buyers say they will do</h2>
<p>The World Gold Council's {SRC_WGC_IN} includes a survey of Indian consumers. Among those who planned to change or keep their buying, 77% said they would trade down on purity or carat, 76% were considering exchanging old jewellery to pay for new, and 39% said they would buy only at festivals, on auspicious days or when there was an offer. Weddings made up 25% of the expected next jewellery purchases.</p>
<p>The report expects festive and wedding demand to support the fourth quarter, and warns that high prices and a weak rural economy after a poor monsoon could limit volumes. In Q3 2026, India's jewellery demand was about 100 tonnes, down 20% from a year earlier, but worth 16% more in rupees.</p>

<h2>Kerala's own festival calendar</h2>
<ul class="list"><li><strong>Onam (August or September).</strong> NewsBytes reported in August 2026 that Kerala gold shops were aiming for record Onam sales of about ₹10,000 crore, compared with ₹7,000 to ₹8,000 crore the year before. That is a target reported by the industry, not a measured result. See {SRC_ONAM}.</li>
<li><strong>Akshaya Tritiya (April or May).</strong> Many families treat it as an auspicious day to buy gold. The World Gold Council noted in 2019 that demand was strong in South India, in particular Kerala and Karnataka, and that lightweight jewellery and coins gained ground. See {SRC_WGC_AT}.</li>
<li><strong>Weddings.</strong> Bridal gold is a major reason for jewellery purchases in many families. It is also the reason a 10% making charge matters: on a large purchase it is a large amount.</li></ul>

<h2>Does it move the rate?</h2>
<p>India is a big part of world jewellery demand. In Q3 2026 India bought about 100 tonnes of the 313 tonnes of jewellery sold worldwide, roughly a third. That is enough to matter for the market. But in the same quarter ETFs added 211 tonnes and central banks an estimated 321 tonnes, which together are more than five times India's jewellery buying. So a strong festival season can support the world price, while the daily Kerala rate still moves mostly with the dollar price of gold and the rupee. For how the pieces fit, see <a href="{G4}">who controls the gold price</a> and <a href="{G5}">how the world price becomes your rate</a>.</p>

<h2>What this means when you shop</h2>
<ul class="list"><li><strong>Budget by weight, not by rate.</strong> A lighter piece costs less at any rate. At today's rate a 4 g plain 22K piece comes to about ₹{pg.inr(b4)} and an 8 g (one pavan) piece to about ₹{pg.inr(b8)}, with a 10% making charge and 3% GST. Change the making charge to match your jeweller's quote.</li>
<li><strong>Compare the offers, not the rate.</strong> The rate is the same board rate. Making charge discounts, free gold coins and exchange terms are where shops differ in festival season.</li>
<li><strong>Check the exchange value of old gold.</strong> If you exchange, ask how the shop deducts for purity and wastage, and get it in writing.</li>
<li><strong>Do not rush because a shop is crowded.</strong> There is no special festival rate: the board rate comes from the same inputs on any day. See the <a href="gold-rate-history.html">rate history</a> for how it moves.</li>
<li><strong>Keep the hallmark and the bill.</strong> Check the BIS mark and the 6-character HUID on the piece.</li></ul>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
<p class="small"><a href="ml/{G6}" hreflang="ml-IN" lang="ml">മലയാളത്തിൽ വായിക്കുക</a> (read this guide in Malayalam)</p>
{_more(G6)}"""
    return eg._page(base, G6, title, desc, updated, [node, _article(base, G6, title, desc, updated)], "Festival and wedding demand", main, alt=base + "ml/" + G6)


def pavan(base, rate, date, updated, days):
    g, pv = pg.inr(rate), pg.inr(rate * 8)
    title = f"1 Pavan Gold Rate Today in Kerala: Price ₹{pv} (22K)"
    desc = (f"1 pavan gold price in Kerala today ({pg.dlabel(date, 'en')}): ₹{pv} for 22K (8 g). Half pavan to 10 pavan, "
            f"24K and 18K, and the bill with making charge and GST.")
    ds = sorted(days.items())
    prev = [(d_, v) for d_, v in ds if d_ < date]
    chg = ""
    if prev:
        pd, pvv = prev[-1]
        diff = round((rate - pvv) * 8)
        chg = ("up" if diff > 0 else "down" if diff < 0 else "unchanged")
        chg = (f"That is {chg} ₹{pg.inr(abs(diff))} per pavan compared with {pg.dlabel(pd, 'en')}." if diff else
               f"That is unchanged compared with {pg.dlabel(pd, 'en')}.")
    rows = ""
    for lbl, n in (("¼ pavan", 2), ("½ pavan", 4), ("1 pavan", 8), ("1½ pavan", 12), ("2 pavan", 16), ("2½ pavan", 20), ("3 pavan", 24), ("4 pavan", 32), ("5 pavan", 40), ("10 pavan", 80), ("15 pavan", 120), ("20 pavan", 160), ("25 pavan", 200), ("50 pavan", 400)):
        gold, b = pg.bill(rate, n)
        rows += f"<tr><td>{lbl} ({n} g)</td><td>₹{pg.inr(gold)}</td><td>₹{pg.inr(b)}</td></tr>"
    pur = "".join(f"<tr><td>{k}K</td><td>₹{pg.inr(rc.gram(rate, k))}</td><td>₹{pg.inr(rc.pavan(rate, k))}</td></tr>" for k in (22, 24, 18))
    hist = ""
    last = ds[-10:][::-1]
    for i, (d_, v) in enumerate(last):
        j = len(ds) - 1 - i
        pvv = ds[j - 1][1] if j > 0 else None
        df = None if pvv is None else (v - pvv) * 8
        ch = "–" if not df else ("+" if df > 0 else "−") + "₹" + pg.inr(abs(df))
        hist += f"<tr><td>{pg.dlabel(d_, 'en')}</td><td>₹{pg.inr(v * 8)}</td><td>{ch}</td></tr>"
    b8 = pg.bill(rate, 8)[1]
    bym = {}
    for d_, v in ds:
        bym.setdefault(d_[:7], []).append((d_, v))
    mrows = ""
    for ym in sorted(bym, reverse=True)[:12]:
        pts = bym[ym]
        if len(pts) < 7:
            continue
        lo = min(pts, key=lambda x: (x[1], x[0])); hi = max(pts, key=lambda x: (x[1], x[0]))
        mname = pg.MONTHS_LONG_EN[int(ym[5:7]) - 1] + " " + ym[:4]
        mrows += (f"<tr><td>{mname}</td><td>₹{pg.inr(lo[1] * 8)}<br><small>{pg.dlabel(lo[0], 'en')[:-5]}</small></td>"
                  f"<td>₹{pg.inr(hi[1] * 8)}<br><small>{pg.dlabel(hi[0], 'en')[:-5]}</small></td></tr>")
    mkrows = ""
    for m_ in (5, 8, 10, 12, 15, 20):
        gold8 = rate * 8
        mk_ = gold8 * m_ / 100
        gst_ = (gold8 + mk_) * 0.03
        mkrows += f"<tr><td>{m_}%</td><td>₹{pg.inr(mk_)}</td><td>₹{pg.inr(gst_)}</td><td>₹{pg.inr(gold8 + mk_ + gst_)}</td></tr>"
    faqs = [
        ("What is the price of 1 pavan gold today in Kerala?",
         f"On {pg.dlabel(date, 'en')}, 1 pavan (8 grams) of 22K gold is ₹{pv} for the gold alone. With a 10% making charge and 3% GST an example bill is about ₹{pg.inr(b8)}."),
        ("How much for 1 pavan gold in Kerala?",
         f"1 pavan (8 grams) of 22K gold is ₹{pv} in Kerala on {pg.dlabel(date, 'en')}, for the gold alone. Add the making charge and 3% GST for the jewellery bill."),
        ("How much is 1 pavan of gold in Kerala?", f"On {pg.dlabel(date, 'en')} 1 pavan of 22K gold is ₹{pv} (₹{g} per gram x 8 grams)."),
        ("How much is 1 pavan in India?",
         f"A pavan is the Kerala unit for 8 grams of gold, and the rate here is the Kerala board rate: ₹{pv} on {pg.dlabel(date, 'en')}. "
         "India has no single national rate, so other states can differ slightly."),
        ("How many grams is 1 pavan?", "One pavan is 8 grams. It is also spelled pavan, pawan or pawn, and in English it is called a sovereign (8 g in this sense), so 1 sovereign of gold in Kerala means the same 8 grams."),
        ("What is the price of half a pavan?", f"Half a pavan is 4 grams. On {pg.dlabel(date, 'en')} that is ₹{pg.inr(rate * 4)} for the gold alone in 22K."),
        ("What is the price of 1 pavan in 24K and 18K?",
         f"On {pg.dlabel(date, 'en')}, 1 pavan of 24K gold is ₹{pg.inr(rc.pavan(rate, 24))} and 1 pavan of 18K gold is ₹{pg.inr(rc.pavan(rate, 18))}."),
        ("Why is my jeweller's price for a pavan higher than this?",
         "The rate here is for the gold alone. A jewellery bill also has the making charge, 3% GST and sometimes a deduction for stones or wastage."),
        ("Is the pavan rate the same in Kochi, Thrissur and Kozhikode?",
         "Kerala jewellers mostly follow one daily board rate, so the pavan rate is the same across the state. Making charges and offers differ between shops."),
    ]
    node, faq_html = eg._faq(faqs)
    main = f"""<p class="crumb"><a href="./">Home</a> › 1 pavan gold rate</p>
<h1>1 Pavan Gold Rate and Price in Kerala Today</h1>
<p class="lead">On {esc(pg.dlabel(date, 'en'))}, the 1 pavan (8 grams) gold price in Kerala is ₹{pv} for 22K. The 22K gold rate is ₹{g} per gram. {esc(chg)}</p>
{pg.stamp_html(updated, "en")}
<p class="small"><a href="ml/{PAVAN}" hreflang="ml-IN" lang="ml">മലയാളത്തിൽ വായിക്കുക</a> (read this page in Malayalam)</p>
<div class="rate-card"><div><span class="rk">22K 1 pavan (8 g)</span><span class="rv">₹{pv}</span></div><div><span class="rk">22K per gram</span><span class="rv">₹{g}</span></div></div>
<p lang="ml">ഇന്ന് 1 പവൻ (8 ഗ്രാം) 22K സ്വർണത്തിന് ₹{pv}. ഗ്രാമിന് ₹{g}.</p>

<h2>1 pavan gold rate today in Kerala: half pavan to 10 pavan (22K)</h2>
<table class="rt"><tr><th>Weight</th><th>Gold value</th><th>Example bill</th></tr>{rows}</table>
<p class="small">The example bill adds a 10% making charge and 3% GST to the gold value. Your jeweller's making charge decides the real amount. See <a href="{G2}">how to calculate the price</a>.</p>

<h2>1 pavan gold rate by purity: 22K, 24K and 18K</h2>
<table class="rt"><tr><th>Purity</th><th>Per gram</th><th>Per pavan (8 g)</th></tr>{pur}</table>

<h2>1 pavan gold rate in Kerala, last 10 days</h2>
<table class="rt"><tr><th>Date</th><th>1 pavan (22K)</th><th>Change</th></tr>{hist}</table>
<p class="small"><a href="gold-rate-history.html">Full Kerala gold rate history since 2025</a></p>

<h2>1 pavan gold rate by month: low and high</h2>
<table class="rt"><tr><th>Month</th><th>Lowest 1 pavan</th><th>Highest 1 pavan</th></tr>{mrows}</table>
<p class="small">Built from the daily 22K board rates saved on this site (every day since 1 December 2025). The current month is shown up to today.</p>

<h2>1 pavan jewellery price at different making charges</h2>
<table class="rt"><tr><th>Making</th><th>Amount</th><th>3% GST</th><th>Total</th></tr>{mkrows}</table>
<p class="small">Gold value ₹{pv} at today's rate. Making charges are set by each jeweller, so ask for the percentage or the rupee-per-gram figure in writing. <a href="{G2}">How the jewellery price is worked out</a>.</p>

<h2>Pavan, sovereign, gram and tola</h2>
<table class="rt"><tr><th>Unit</th><th>Equal to</th></tr><tr><td>1 pavan</td><td>8 grams = 1 sovereign</td></tr><tr><td>1 pavan</td><td>0.8 of 10 grams, or about 0.69 tola</td></tr><tr><td>10 grams</td><td>1.25 pavan</td></tr><tr><td>100 grams</td><td>12.5 pavan</td></tr><tr><td>1 kg</td><td>125 pavan</td></tr></table>
<p class="small">A tola is about 11.66 g. Kerala shops quote in pavan and gram, not tola.</p>

<h2>What is a pavan?</h2>
<p>A pavan is the unit Kerala uses for gold weight. One pavan is 8 grams. To get the pavan price, multiply the gram rate by 8: ₹{g} × 8 = ₹{pv}. The rate is the morning board rate for 22K (916) gold announced by the gold merchants' association, which most Kerala shops follow. For how that rate is decided, read <a href="{G1}">how Kerala's gold rate is decided every day</a>.</p>

<h2>Questions people ask</h2>
<div class="faq">{faq_html}</div>
<h2>More</h2>
<ul class="list"><li><a href="./">Kerala gold rate today</a></li><li><a href="gold-rate-1-gram-22k-today.html">1 gram gold rate today</a></li><li><a href="will-gold-rate-increase-in-kerala.html">Will the gold rate increase in Kerala?</a></li><li><a href="gold-rate-kochi.html">Gold rate in Kochi</a></li><li><a href="gold-rate-thrissur.html">Gold rate in Thrissur</a></li><li><a href="gold-rate-kozhikode.html">Gold rate in Kozhikode</a></li><li><a href="{HUB}">Gold buying guides</a></li></ul>
<p class="small">Rates are indicative and not financial advice.</p>"""
    return eg._page(base, PAVAN, title, desc, updated, [node], "1 pavan gold rate", main, alt=base + "ml/" + PAVAN)


def hub(base, rate, date, updated):
    title = "Kerala Gold Buying Guides: Rate, Price and Purity"
    desc = "Plain guides for Kerala gold buyers: how the daily rate is decided, how to work out a jewellery bill, and 22K versus 24K versus 18K."
    cards = [(G1, "How Kerala's gold rate is decided every day", "Who announces the rate, what moves it and why your bill differs."),
             (G2, "How to calculate gold jewellery price in Kerala", "Formula, a worked example at today's rate and a table of weights."),
             (G3, "22K, 916, 24K and 18K gold: which to buy", "Purity, price by karat today and what each is best for."),
             (G4, "Who controls the gold price: buyers, sellers and the market", "Who buys, who sells, and what moves the price, with Q3 2026 figures."),
             (G5, "From London to Kerala: how the world gold price becomes your rate", "Dollar price, rupee, purity, 15% import duty, board rate and your bill."),
             (G6, "Festival and wedding demand: does it move Kerala gold rates?", "Onam, Akshaya Tritiya, Dhanteras and weddings: what the data says and how to shop.")]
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
<p class="small">Malayalam: <a href="ml/{G4}" hreflang="ml-IN" lang="ml">ആരാണ് സ്വർണവില നിർണയിക്കുന്നത്?</a> · <a href="ml/{G5}" hreflang="ml-IN" lang="ml">ലണ്ടനിൽ നിന്ന് കേരളത്തിലേക്ക്</a> · <a href="ml/{G6}" hreflang="ml-IN" lang="ml">ഉത്സവ, വിവാഹ ഡിമാൻഡ്</a></p>
<h2>From the blog</h2>
<ul class="list"><li><a href="blog/{bg.SLUG_I}.html"><strong>Iran strikes: what Kerala gold did last time</strong></a></li>\n<li><a href="blog/{bg.SLUG_F}.html"><strong>Gold rate on Onam and Akshaya Tritiya 2026: what our daily data shows</strong></a></li>\n<li><a href="blog/{bg.SLUG_M}.html"><strong>Making charge on gold jewellery in Kerala: what is normal</strong></a></li>
<li><a href="blog/{bg.SLUG_J}.html"><strong>Bank of Japan rate hike: what it means for the Kerala gold rate</strong></a></li>
<li><a href="blog/{bg.SLUG_H}.html"><strong>BIS hallmark and HUID: how to check before you buy</strong></a></li>
<li><a href="blog/{bg.SLUG_N}.html"><strong>Why the Kerala gold rate fell in November 2026</strong></a></li>
<li><a href="blog/{bg.SLUG_S}.html"><strong>Selling old gold in Kerala: how to get a fair price</strong></a></li>
<li><a href="blog/{bg.SLUG_L}.html"><strong>Gold loan or selling gold in Kerala: which suits you</strong></a></li></ul>
<p class="small">All posts: <a href="blog/">Kerala Gold Rate Blog</a>.</p>
<p class="small">See also <a href="./">today's Kerala gold rate</a>, <a href="gold-rate-history.html">rate history</a> and <a href="gold-rate-dubai-vs-kerala.html">Dubai vs Kerala</a>.</p>"""
    node = {"@type": "CollectionPage", "@id": base + HUB + "#collection", "name": title, "description": desc, "url": base + HUB}
    return eg._page(base, HUB, title, desc, updated, [node], "Gold guides", main)


def all_pages(base, rate, date, updated, days=None):
    return {HUB: hub(base, rate, date, updated), G1: g1(base, rate, date, updated),
            G2: g2(base, rate, date, updated), G3: g3(base, rate, date, updated),
            G4: g4(base, rate, date, updated), G5: g5(base, rate, date, updated),
            G6: g6(base, rate, date, updated),
            PAVAN: pavan(base, rate, date, updated, days or {})}
