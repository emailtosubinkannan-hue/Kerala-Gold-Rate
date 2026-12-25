"""Shared page furniture for every inner page (everything except the two home pages):
the gold-shimmer hero heading used on the district pages, a notification bell and an Install app button in the
header, the web-app manifest link and the site-ui.js script. decorate() is idempotent, so running it on an already
decorated page changes nothing."""
import re

SKIP = ("index.html", "ml/index.html", "404.html", "embed.html", "explainer.html", "widget.html")

BELL = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 8.5 3 8.5H3S6 15 6 8"/>'
        '<path d="M10.3 20a2 2 0 0 0 3.4 0"/><path class="bo" d="M3 3l18 18"/></svg><i class="bd"></i>')
THEME_JS = "<script>(function(d){var h=d.documentElement,K='kgr_theme';try{var t=localStorage.getItem(K);if(t==='dark'||t==='light')h.setAttribute('data-theme',t)}catch(e){}d.addEventListener('click',function(e){if(!e.target.closest||!e.target.closest('.thm'))return;var c=h.getAttribute('data-theme')||(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'),n=c==='dark'?'light':'dark';function go(){h.setAttribute('data-theme',n)}try{localStorage.setItem(K,n)}catch(x){}if(d.startViewTransition&&!matchMedia('(prefers-reduced-motion: reduce)').matches)d.startViewTransition(go);else go()})})(document)</script>"
THEME_SVG = '<svg class="sun" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/></svg><svg class="moon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>'
TXT = {
    "en": ("Turn on rate notifications", "Install app"),
    "ml": ("വില അറിയിപ്പുകൾ ഓണാക്കുക", "ആപ്പ് ഇൻസ്റ്റാൾ"),
}


def eligible(rel):
    rel = rel.replace("\\", "/")
    return rel.endswith(".html") and rel not in SKIP and not rel.startswith("google")


def _hero(html):
    if 'class="phero"' in html:
        return html
    m = re.search(r'<main class="page">\n?', html)
    if not m:
        return html
    start = m.end()
    h1 = re.search(r'<h1[^>]*>.*?</h1>', html[start:], re.S)
    if not h1:
        return html
    seg_end = start + h1.end()
    # only the crumb (before the h1) and the lead and stamp lines (right after it) move into the hero
    before = html[start:start + h1.start()]
    crumb = re.fullmatch(r'\s*(<p class="crumb">.*?</p>)?\s*', before, re.S)
    if not crumb:
        return html
    parts = [crumb.group(1) or "", h1.group(0)]
    pos = seg_end
    for cls in ("lead", "stamp"):
        mm = re.match(r'\s*(<p class="%s"[^>]*>.*?</p>)' % cls, html[pos:], re.S)
        if mm:
            parts.append(mm.group(1))
            pos += mm.end()
    hero = ('<section class="phero phero-gen"><span class="gems" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></span>'
            '<div class="phero-in">' + "\n".join(p for p in parts if p) + '\n</div></section>\n')
    return html[:m.start()] + hero + '<main class="page">\n' + html[pos:].lstrip("\n")


def _header(html, ml):
    if 'class="top-act"' in html or '<div class="zari"' not in html:
        return html
    bell_t, inst_t = TXT["ml" if ml else "en"]
    act = ('<span class="top-act"><button type="button" class="kbell" id="kbell" aria-label="%s" title="%s">%s</button>'
           '<button type="button" class="kinst" id="kinst">%s</button></span>' % (bell_t, bell_t, BELL, inst_t))
    return html.replace('</div><div class="zari"', act + '</div><div class="zari"', 1)


def _theme(html, ml):
    if 'class="kthm thm"' in html:
        return html
    label = "വെളിച്ചം അല്ലെങ്കിൽ ഇരുണ്ട തീം" if ml else "Light or dark theme"
    btn = '<button type="button" class="kthm thm" aria-label="%s" title="%s">%s</button>' % (label, label, THEME_SVG)
    return html.replace('<span class="top-act">', '<span class="top-act">' + btn, 1)


def _nav(html, ml, rel):
    """Site-wide Blog link in the header menu of every English inner page (the blog itself marks it current)."""
    if ml or 'href="/blog/"' in html.split("</header>", 1)[0]:
        return html
    cur = ' aria-current="page"' if rel.startswith("blog/") else ""
    return re.sub(r'(<nav aria-label="Pages"><a href="(?:\./|/)">Home</a>)', r'\1<a href="/blog/"%s>Blog</a>' % cur, html, count=1)


def _head(html, ml, rel=""):
    pre = "../" if ml else ("/" if rel.startswith("blog/") else "")
    if "kgr_theme" not in html:
        html = html.replace("</head>", THEME_JS + "\n</head>", 1)
    if 'rel="manifest"' not in html:
        html = html.replace('<link rel="stylesheet" href="%spages.css">' % pre,
                            '<link rel="manifest" href="/manifest.webmanifest?v=5">\n<meta name="theme-color" content="#0E3B2E">\n'
                            '<link rel="stylesheet" href="%spages.css">' % pre, 1)
    if "hero-pattern.webp" not in html:
        html = html.replace('<link rel="stylesheet" href="%spages.css">' % pre,
                            '<link rel="preload" href="/hero-pattern.webp" as="image" type="image/webp">\n'
                            '<link rel="stylesheet" href="%spages.css">' % pre, 1)
    html = re.sub(r'site-ui\.js\?v=\d+', 'site-ui.js?v=2', html)
    if "site-ui.js" not in html:
        html = html.replace('<script src="%sbg.js" defer></script>' % pre,
                            '<script src="%sbg.js" defer></script>\n<script src="/site-ui.js?v=2" defer></script>' % pre, 1)
    return html


def _foot(html, ml, rel=""):
    """Footer link to the method / corrections / terms page, on every page that has the Privacy link."""
    if "gold-rate-methodology.html" in html.split("<footer", 1)[-1] or "<footer" not in html:
        return html
    pre = "../" if ml else ""
    pat = re.compile(r'(<a href="%sprivacy\.html">[^<]*</a>)' % re.escape(pre))
    if not pat.search(html.split("<footer", 1)[-1]):
        ig = '<a href="https://www.instagram.com/keralagoldrates.in/"'
        head, foot = html.rsplit("<footer", 1)
        if ig not in foot:
            return html
        link = ('<a href="../gold-rate-methodology.html" hreflang="en-IN" lang="en-IN">How we calculate (English)</a>' if ml
                else '<a href="%sgold-rate-methodology.html">How we calculate</a>' % ("/" if rel.startswith("blog/") else ""))
        return head + "<footer" + foot.replace(ig, link + " · " + ig, 1)
    link = ('<a href="%sgold-rate-methodology.html" hreflang="en-IN" lang="en-IN">How we calculate (English)</a>' if ml else
            '<a href="gold-rate-methodology.html">How we calculate</a>') % pre if ml else '<a href="%sgold-rate-methodology.html">How we calculate</a>' % ("/" if rel.startswith("blog/") else "")
    head, foot = html.rsplit("<footer", 1)
    foot = pat.sub(lambda m: m.group(1) + " · " + link, foot, count=1)
    return head + "<footer" + foot


ML_LABELS = {"Pages": "പേജുകൾ", "Karat": "കാരറ്റ്", "Metal": "ലോഹം", "Close": "അടയ്ക്കുക", "Sections": "വിഭാഗങ്ങൾ", "More": "കൂടുതൽ",
             "Live market": "തത്സമയ വിപണി", "Making charge (%)": "പണിക്കൂലി (%)", "Share and calculate": "പങ്കിടുക, കണക്കാക്കുക",
             "Calculate your bill": "ബിൽ കണക്കാക്കുക", "Language": "ഭാഷ", "Notifications": "അറിയിപ്പുകൾ",
             "Kerala Gold Rate app icon": "കേരള സ്വർണവില ആപ്പ് ചിഹ്നം", "Kerala Gold Rate logo": "കേരള സ്വർണവില ലോഗോ",
             "Kerala Gold Rate coin": "കേരള സ്വർണവില നാണയം", "Kerala Gold Rate gold coin logo": "കേരള സ്വർണവില സ്വർണനാണയ ലോഗോ",
             "UAE flag": "യുഎഇ പതാക", "Saudi Arabia flag": "സൗദി അറേബ്യ പതാക", "Qatar flag": "ഖത്തർ പതാക",
             "Kuwait flag": "കുവൈറ്റ് പതാക", "Oman flag": "ഒമാൻ പതാക", "Bahrain flag": "ബഹ്റൈൻ പതാക"}


_ML_CH = re.compile("[\u0d00-\u0d7f]")
_GST = re.compile(r"(?<![A-Za-z])GST(?![A-Za-z])(?:-(?=[\u0d00-\u0d7f]))?")


def _ml_gst(html):
    """Malayalam pages say ജിഎസ്ടി. English source titles and scripts are left as they are."""
    def fix(t):
        if _ML_CH.search(t) or re.fullmatch(r"\s*GST(\s*\(3%\))?\s*", t):
            return _GST.sub("ജിഎസ്ടി", t)
        return t
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", html, flags=re.S)
    for i, p in enumerate(parts):
        if not i % 2:
            parts[i] = re.sub(r"(^|>)([^<>]+)", lambda m: m.group(1) + fix(m.group(2)), p)
            parts[i] = re.sub(r'((?:content|alt|title|aria-label)=")([^"]*)', lambda m: m.group(1) + fix(m.group(2)), parts[i])
        elif "application/ld+json" in p[:60]:
            parts[i] = re.sub(r'"(?:[^"\\]|\\.)*"', lambda m: fix(m.group(0)), p)
    return "".join(parts)


def _ml_text(html):
    """Malayalam pages: put shared labels and the links to the English page into Malayalam."""
    html = re.sub(r'\b(aria-label|alt)="([^"]*)"', lambda m: '%s="%s"' % (m.group(1), ML_LABELS.get(m.group(2), m.group(2))), html)
    for en, ml_ in (("Read this page in English", "ഈ പേജ് ഇംഗ്ലീഷിൽ വായിക്കുക"), ("Read this guide in English", "ഈ ഗൈഡ് ഇംഗ്ലീഷിൽ വായിക്കുക"),
                    ("How we calculate (English)", "ഞങ്ങൾ കണക്കാക്കുന്ന രീതി (ഇംഗ്ലീഷിൽ)")):
        html = re.sub(r'<a ([^>]*)lang="en-IN">%s</a>' % re.escape(en), lambda m: '<a %slang="ml">%s</a>' % (m.group(1).replace('hreflang="ml"', 'hreflang="en-IN"'), ml_), html)
    def when(m):
        h = int(m.group(1)) % 12 + (12 if m.group(3) == "PM" else 0)
        part = "രാവിലെ" if 4 <= h < 12 else "ഉച്ചയ്ക്ക്" if 12 <= h < 16 else "വൈകിട്ട്" if 16 <= h < 19 else "രാത്രി"
        return f"{part} {m.group(1)}:{m.group(2)} (ഇന്ത്യൻ സമയം)"
    html = re.sub(r"\b(\d{1,2}):(\d\d)[ \u00a0]?(AM|PM) IST\b", when, html)
    html = _ml_gst(html)
    return html.replace("ഗൾഫ് vs കേരള", "ഗൾഫ്–കേരള").replace(" vs കേരള", " – കേരള")


# Google Tag Manager, exactly as Google gives it, straight after <head> on every page.
GTM_ID = "GTM-P8LR787T"
GTM = """<script async src="https://www.googletagmanager.com/gtm.js?id=%s"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>""" % GTM_ID
NO_TAG = {"embed.html", "explainer.html"}   # the widget runs inside other people's sites; the explainer is only filmed


def tag(rel, html):
    rel = rel.replace("\\", "/")
    if not rel.endswith(".html") or rel in NO_TAG or rel.startswith("google") or GTM_ID in html:
        return html
    return html.replace("<head>", "<head>\n" + GTM, 1)


def decorate(rel, html):
    rel = rel.replace("\\", "/")
    if not eligible(rel) or '<header class="top">' not in html:
        return html
    ml = rel.startswith("ml/")
    html = _hero(html)
    html = _header(html, ml)
    html = _theme(html, ml)
    html = _nav(html, ml, rel)
    html = _head(html, ml, rel)
    html = _foot(html, ml, rel)
    return _ml_text(html) if ml else html
