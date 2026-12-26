"""Adds a small 'Keep exploring' block of contextual internal links before </main> on generated pages.
Links rotate by page index so every guide / Gulf / district page gets a fair share of inbound links."""
import os, re
import pages_gen as pg

ROOT = os.path.dirname(os.path.abspath(__file__))

# slug -> (English anchor, Malayalam anchor)
A = {
    "gold-rate-1-pavan-kerala.html": ("1 pavan gold rate today", "1 പവൻ സ്വർണവില ഇന്ന്"),
    "gold-rate-1-gram-22k-today.html": ("1 gram gold rate today (22K)", "1 ഗ്രാം 22K സ്വർണവില ഇന്ന്"),
    "highest-gold-rate-kerala.html": ("Highest gold rate in Kerala", "കേരളത്തിലെ ഏറ്റവും ഉയർന്ന സ്വർണവില"),
    "will-gold-rate-increase-in-kerala.html": ("Will the gold rate increase in Kerala?", "കേരളത്തിൽ സ്വർണവില കൂടുമോ?"),
    "gold-rate-history.html": ("Kerala gold rate history", "കേരള സ്വർണവില ചരിത്രം"),
    "gold-rate-dubai-vs-kerala.html": ("Gold rate Dubai vs Kerala", "ദുബായ് vs കേരള സ്വർണവില"),
    "gulf-gold-rate-today.html": ("Gulf gold rate today", "ഗൾഫ് സ്വർണവില ഇന്ന്"),
    "uae-gold-rate-today.html": ("UAE gold rate today", "യുഎഇ സ്വർണവില ഇന്ന്"),
    "saudi-gold-rate-today.html": ("Saudi gold rate today", "സൗദി സ്വർണവില ഇന്ന്"),
    "qatar-gold-rate-today.html": ("Qatar gold rate today", "ഖത്തർ സ്വർണവില ഇന്ന്"),
    "kuwait-gold-rate-today.html": ("Kuwait gold rate today", "കുവൈറ്റ് സ്വർണവില ഇന്ന്"),
    "oman-gold-rate-today.html": ("Oman gold rate today", "ഒമാൻ സ്വർണവില ഇന്ന്"),
    "bahrain-gold-rate-today.html": ("Bahrain gold rate today", "ബഹ്റൈൻ സ്വർണവില ഇന്ന്"),
    "guide-how-kerala-gold-rate-is-decided.html": ("How the Kerala gold rate is decided", "കേരളത്തിലെ സ്വർണവില എങ്ങനെ നിശ്ചയിക്കുന്നു"),
    "guide-22k-916-vs-24k-vs-18k-gold-kerala.html": ("22K (916) vs 24K vs 18K gold", "22K, 24K, 18K വ്യത്യാസം"),
    "guide-gold-jewellery-price-calculation-kerala.html": ("How jewellery price is calculated", "ആഭരണ വില കണക്കാക്കുന്ന വിധം"),
    "guide-who-controls-gold-price-buyers-sellers.html": ("Who controls the gold price", "സ്വർണവില ആരാണ് നിയന്ത്രിക്കുന്നത്"),
    "guide-world-gold-price-to-kerala-rate.html": ("World gold price to Kerala rate", "അന്താരാഷ്ട്ര സ്വർണവിലയും കേരള നിരക്കും"),
    "guide-festival-wedding-demand-kerala-gold-rate.html": ("Festival and wedding demand", "ഉത്സവ, വിവാഹ ഡിമാൻഡ്"),
    "gold-guides.html": ("All gold buying guides", "എല്ലാ ഗൈഡുകളും"),
    "akgsma-gold-rate-today.html": ("AKGSMA gold rate today", "AKGSMA സ്വർണവില ഇന്ന് (English)"),
    "making-charge-calculator-kerala.html": ("Making charge calculator", "പണിക്കൂലി കാൽക്കുലേറ്റർ (English)"),
    "gold-rate-916-kerala.html": ("916 gold rate today in Kerala", "916 സ്വർണവില (English)"),
    "gold-rate-24-carat-kerala.html": ("24 carat gold rate today in Kerala", "24 കാരറ്റ് സ്വർണവില (English)"),
    "gold-rate-yesterday-kerala.html": ("Gold rate yesterday in Kerala", "ഇന്നലത്തെ സ്വർണവില (English)"),
    "gold-rate-news-kerala.html": ("Kerala gold price news", "സ്വർണവില വാർത്ത (English)"),
    "silver-rate-kerala-today.html": ("Silver rate today in Kerala", "വെള്ളി വില ഇന്ന് (English)"),
}
GUIDES = [s for s in A if s.startswith("guide-")]
COUNTRIES = ["uae-gold-rate-today.html", "saudi-gold-rate-today.html", "qatar-gold-rate-today.html", "kuwait-gold-rate-today.html", "oman-gold-rate-today.html", "bahrain-gold-rate-today.html"]
SLUGS = [c[0] for c in pg.CITIES]
CITY = {c[0]: c for c in pg.CITIES}
MONTH = re.compile(r"^gold-rate-kerala-[a-z]+-\d{4}\.html$")
HEAD = {"en": "Keep exploring", "ml": "കൂടുതൽ വായിക്കാം"}


def _kind(name):
    if name.startswith("gold-rate-") and name[10:-5] in CITY:
        return "district"
    if MONTH.match(name):
        return "month"
    if name.startswith("guide-"):
        return "guide"
    if name in COUNTRIES or name == "gulf-gold-rate-today.html":
        return "gulf"
    if name == "gold-rate-dubai-vs-kerala.html":
        return "dubai"
    if name in ("gold-rate-1-pavan-kerala.html", "gold-rate-1-gram-22k-today.html",
                "will-gold-rate-increase-in-kerala.html", "highest-gold-rate-kerala.html"):
        return "qa"
    return None


def _picks(kind, name, n):
    g = GUIDES
    pavan, gram = "gold-rate-1-pavan-kerala.html", "gold-rate-1-gram-22k-today.html"
    hi, will = "highest-gold-rate-kerala.html", "will-gold-rate-increase-in-kerala.html"
    hub = "gulf-gold-rate-today.html"
    ak = "akgsma-gold-rate-today.html"
    ye = "gold-rate-yesterday-kerala.html"
    g9 = "gold-rate-916-kerala.html"
    mc = "making-charge-calculator-kerala.html"
    sv = "silver-rate-kerala-today.html"
    g24 = "gold-rate-24-carat-kerala.html"
    if kind == "district":
        return [pavan, ak, mc, sv, g9, g24, "gold-rate-news-kerala.html", ye, hi, g[n % 6], g[(n + 2) % 6], hub, COUNTRIES[n % 4]]
    if kind == "month":
        return [hi, mc, ak, sv, g24, "gold-rate-news-kerala.html", ye, pavan, will, g[n % 6], "gold-rate-dubai-vs-kerala.html", "gold-rate-history.html"]
    if kind == "guide":
        mine = g.index(name) if name in g else 0
        others = [x for x in g if x != name]
        return [pavan, mc, ak, sv, g9, g24, gram, hi, others[(mine) % 5], others[(mine + 2) % 5], COUNTRIES[mine % 4], "gold-guides.html"]
    if kind == "gulf":
        return ["gold-rate-dubai-vs-kerala.html", g[4], g[2], pavan, hi, hub if name != hub else COUNTRIES[0]] + [c for c in COUNTRIES if c != name]
    if kind == "dubai":
        return [hub] + COUNTRIES + [g[4], g[2], hi]
    if kind == "qa":
        return [x for x in (pavan, ak, sv, "gold-rate-news-kerala.html", g9, g24, gram, hi, will) if x != name] + [g[2], g[1], hub, "gold-rate-dubai-vs-kerala.html"]
    return []


def block(rel, content):
    lang = "ml" if rel.startswith("ml/") else "en"
    name = os.path.basename(rel)
    kind = _kind(name)
    if not kind or "</main>" not in content:
        return content
    if kind == "district":
        n = SLUGS.index(name[10:-5])
    elif kind == "month":
        n = int(re.search(r"(\d{4})", name).group(1)) * 12 + list(
            ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
        ).index(name.split("-")[3])
    else:
        n = 0
    items = []
    for s in _picks(kind, name, n):
        if s == name:
            continue
        ml_ok = lang == "ml" and os.path.exists(os.path.join(ROOT, "ml", s))
        href = s if (lang == "en" or ml_ok) else "../" + s
        if f'href="{href}"' in content or s in [i[0] for i in items]:
            continue
        items.append((s, href, A[s][1 if (lang == "ml") else 0]))
    # districts: add 3 neighbouring district links on guides/gulf/month for keyword-rich anchors
    if kind in ("guide", "month", "qa"):
        base_n = n if kind == "month" else (g_n(name))
        for d in (SLUGS[(base_n) % 14], SLUGS[(base_n + 5) % 14], SLUGS[(base_n + 9) % 14]):
            s = f"gold-rate-{d}.html"
            href = s
            if f'href="{href}"' in content:
                continue
            c = CITY[d]
            items.append((s, href, f"Gold rate in {c[1]}" if lang == "en" else f"{c[2]} സ്വർണവില ഇന്ന്"))
    items = items[:9]
    if not items:
        return content
    lis = "".join(f'<li><a href="{h}">{t}</a></li>' for _, h, t in items)
    html = f'<section class="blk related"><h2>{HEAD[lang]}</h2><ul class="list">{lis}</ul></section>\n'
    i = content.rindex("</main>")
    return content[:i] + html + content[i:]


def g_n(name):
    return sum(map(ord, name)) % 14
