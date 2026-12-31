"""Supplied page pictures: the link preview (og:image) and one picture on the page, above the first section heading."""
import re

# page -> (file name in img/pages, alt text)
PAGES = {
    "gold-rate-1-gram-22k-today.html": ("1-gram-22k-gold-rate-today-kerala", "1 gram 22K gold rate today in Kerala: a gold nugget, bangles and a 22K tag"),
    "gold-rate-24-carat-kerala.html": ("24-carat-gold-rate-kerala", "24 carat gold rate in Kerala: 24K gold bars and two bangles by the backwaters"),
    "akgsma-gold-rate-today.html": ("akgsma-gold-rate-today", "AKGSMA gold rate today in Kerala: a 22K board rate badge, a bangle and a gold bar"),
    "gold-rate-dubai-vs-kerala.html": ("dubai-vs-kerala-gold-rate", "Dubai vs Kerala gold rate: gold bars with the Dubai skyline and bangles with a Kerala houseboat"),
    "making-charge-calculator-kerala.html": ("gold-making-charge-calculator", "Gold making charge calculator: a calculator showing 8.50% beside gold bangles"),
    "highest-gold-rate-kerala.html": ("highest-gold-rate-in-kerala", "Highest gold rate in Kerala: a crown, gold bangles, a Kerala map and a rising chart"),
    "gold-rate-1-pavan-kerala.html": ("1-pavan-gold-rate-kerala", "1 pavan gold rate in Kerala: a gold necklace, bangles and a 1 pavan coin"),
    "gold-rate-916-kerala.html": ("916-gold-rate-kerala", "916 gold rate in Kerala: a 916 hallmark mark and two gold bangles"),
    "will-gold-rate-increase-in-kerala.html": ("will-gold-rate-increase-in-kerala", "Will the gold rate increase in Kerala? Stacks of gold coins, a question mark and a rising arrow"),
    "silver-rate-kerala-today.html": ("silver-rate-today-kerala", "Silver rate today in Kerala: 999 silver bars and silver bangles"),
    "gold-rate-yesterday-kerala.html": ("yesterday-gold-rate-kerala", "Yesterday's gold rate in Kerala: a calendar marked Yesterday beside gold bangles"),
    "gulf-gold-rate-today.html": ("gulf-gold-rate-today", "Gulf gold rate today: UAE, Saudi Arabia, Qatar, Kuwait, Oman and Bahrain flags with gold bars and bangles"),
    "uae-gold-rate-today.html": ("uae-gold-rate-today", "UAE gold rate today: UAE flag, Dubai skyline, 24K gold bars and bangles"),
    "saudi-gold-rate-today.html": ("saudi-gold-rate-today", "Saudi gold rate today: Saudi flag, city skyline, 24K gold bars and bangles"),
    "qatar-gold-rate-today.html": ("qatar-gold-rate-today", "Qatar gold rate today: Qatar flag, Doha skyline, 24K gold bars and bangles"),
    "kuwait-gold-rate-today.html": ("kuwait-gold-rate-today", "Kuwait gold rate today: Kuwait flag, Kuwait Towers, 24K gold bars and bangles"),
    "oman-gold-rate-today.html": ("oman-gold-rate-today", "Oman gold rate today: Oman flag, fort and mosque, 24K gold bars and bangles"),
    "bahrain-gold-rate-today.html": ("bahrain-gold-rate-today", "Bahrain gold rate today: Bahrain flag, World Trade Center towers, 24K gold bars and bangles"),
    "guide-festival-wedding-demand-kerala-gold-rate.html": ("festival-wedding-gold-demand", "Festival and wedding gold demand: a woman in a Kerala saree with gold bangles, a lamp, a couple and a rising chart"),
    "guide-world-gold-price-to-kerala-rate.html": ("world-gold-price-to-kerala-rate", "World gold price to Kerala rate: gold bars and a globe, then currency conversion, import costs and taxes"),
    "guide-gold-jewellery-price-calculation-kerala.html": ("gold-jewellery-price-calculation", "How gold jewellery price is calculated: gold price, making charges, wastage and GST beside bangles"),
    "guide-how-kerala-gold-rate-is-decided.html": ("how-kerala-gold-rate-is-decided", "How the Kerala gold rate is decided: world price, rupee exchange rate, local demand and import taxes"),
    "gold-rate-methodology.html": ("how-we-calculate-gold-rates", "How we calculate our rates: AKGSMA 22K board rate × karat ÷ 22 × grams"),
    "gold-guides.html": ("kerala-gold-buying-guides", "Kerala gold buying guides: a woman in a Kerala saree checking a gold necklace by the backwaters"),
    "guide-22k-916-vs-24k-vs-18k-gold-kerala.html": ("22k-916-vs-24k-vs-18k-gold", "22K (916) vs 24K vs 18K gold: three marked gold bars"),
    "guide-who-controls-gold-price-buyers-sellers.html": ("who-controls-the-gold-price", "Who controls the gold price: a woman beside 24K gold bars, with global markets, central banks, bullion traders and government policies"),
}


def apply(rel, html):
    if rel not in PAGES:
        return html
    name, alt = PAGES[rel]
    alt = alt.replace("'", "&#x27;")
    url = f"https://keralagoldrates.in/img/pages/{name}.jpg"
    html = re.sub(r'(<meta property="og:image" content=")[^"]*(">)',
                  lambda m: (f'{m[1]}{url}{m[2]}\n<meta property="og:image:width" content="1200">\n'
                             f'<meta property="og:image:height" content="675">\n<meta name="twitter:image" content="{url}">'), html, count=1)
    html = re.sub(r'(<meta property="og:image:alt" content=")[^"]*(">)', lambda m: m[1] + alt + m[2], html)
    fig = (f'<figure class="bcover"><img src="img/pages/{name}.jpg" srcset="img/pages/{name}.webp 700w, img/pages/{name}.jpg 1200w" '
           f'sizes="(max-width:720px) 100vw, 688px" width="1200" height="675" alt="{alt}" loading="lazy" decoding="async"></figure>\n')
    head, sep, main = html.partition('<main class="page">')
    i = main.find("<h2")
    return head + sep + main[:i] + fig + main[i:] if sep and i >= 0 else html
