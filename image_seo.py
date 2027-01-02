"""Last step of seo.refresh(): make every indexed page point search engines at one real picture.
Adds (1) a chart to the month and history pages, (2) primaryImageOfPage JSON-LD and twitter:image where missing,
(3) image entries in sitemap.xml. Safe to run any number of times."""
import calendar
import glob
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://keralagoldrates.in/"
HOME = "img/home/kerala-gold-rate-today"
HOME_ALT = "Today's gold rate in Kerala, 22K, 24K and 18K: a necklace, bangles, gold bars and coins by the backwaters"
MONTHS = [m.lower() for m in calendar.month_name]
MON_ML = ["", "ജനുവരി", "ഫെബ്രുവരി", "മാർച്ച്", "ഏപ്രിൽ", "മേയ്", "ജൂൺ", "ജൂലൈ", "ഓഗസ്റ്റ്", "സെപ്റ്റംബർ", "ഒക്ടോബർ", "നവംബർ", "ഡിസംബർ"]
# Supplied cover pictures for single pages: page -> (file without extension, alt text)
PAGE_ART = {
    "ml/gold-rate-1-gram-22k-today.html": ("img/ml/gold-rate-1-gram-ml", "ഇന്നത്തെ 1 ഗ്രാം സ്വർണവില, 22K സ്വർണം: സ്വർണക്കട്ടി, നെക്ലേസ്, ജിമിക്കി"),
    "ml/gold-rate-1-pavan-kerala.html": ("img/ml/gold-rate-1-pavan-ml", "ഇന്നത്തെ 1 പവൻ സ്വർണവില, കേരളം 22K 916: 1 പവൻ 8 ഗ്രാം"),
    "gold-rate-news-kerala.html": ("img/news/gold-rate-news-cover", "Gold rate news in Kerala: gold bars, a bangle, a newspaper and a houseboat"),
    "ml/index.html": ("img/ml/gold-rate-home-ml", "കേരളത്തിലെ ഇന്നത്തെ സ്വർണവില: വള, സ്വർണക്കട്ടികൾ, ഫോണിലെ കാൽക്കുലേറ്റർ"),
}
MARK = re.compile(r"<!--IMGSEO-->.*?<!--/IMGSEO-->", re.S)


def save(path, data):
    try:
        with open(path, "rb") as f:
            if f.read() == data:
                return
    except OSError:
        pass
    with open(path, "wb") as f:
        f.write(data)


def chart(name, points, title):
    """1200x675 line chart. Numbers only, so one picture serves both languages."""
    from PIL import Image, ImageDraw, ImageFont

    def font(w, s):
        return ImageFont.truetype(os.path.join(ROOT, "fonts", f"Inter-{w}.otf"), s)

    im = Image.new("RGB", (1200, 675), "#0f3b2e")
    d = ImageDraw.Draw(im)
    cream, gold = "#faedd1", "#d8ae45"
    d.text((70, 48), f"22K ₹/g  ·  {title}", font=font("Bold", 52), fill=cream)
    vals = [v for _, v in points]
    d.text((70, 122), f"▲ ₹{max(vals):,}     ▼ ₹{min(vals):,}", font=font("Medium", 32), fill=gold)
    d.text((1130, 66), "keralagoldrates.in", font=font("Medium", 30), fill=gold, anchor="ra")
    x0, x1, y0, y1 = 170, 1130, 200, 590
    lo, hi = min(vals), max(vals)
    pad = max((hi - lo) * 0.1, 50)
    lo, hi = lo - pad, hi + pad
    for i in range(5):
        v = lo + (hi - lo) * i / 4
        y = y1 - (y1 - y0) * i / 4
        d.line([(x0, y), (x1, y)], fill="#2c5a4a", width=2)
        d.text((x0 - 18, y), f"{round(v):,}", font=font("Medium", 24), fill=cream, anchor="rm")
    n = max(len(points) - 1, 1)
    xy = [(x0 + (x1 - x0) * i / n, y1 - (y1 - y0) * (v - lo) / (hi - lo)) for i, (_, v) in enumerate(points)]
    if len(xy) > 1:
        d.line(xy, fill=gold, width=6, joint="curve")
    for x, y in (xy if len(xy) < 40 else [xy[-1]]):
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=cream)
    d.text((x0, 612), points[0][0], font=font("Medium", 28), fill=cream)
    d.text((x1, 612), points[-1][0], font=font("Medium", 28), fill=cream, anchor="ra")
    for ext, fmt, q, size in (("jpg", "JPEG", 88, (1200, 675)), ("webp", "WEBP", 84, (700, 394))):
        b = io.BytesIO()
        im.resize(size, Image.LANCZOS).save(b, fmt, quality=q)
        save(os.path.join(ROOT, f"{name}.{ext}"), b.getvalue())


def figure(pre, stem, alt):
    alt = alt.replace("'", "&#x27;")
    return (f'<!--IMGSEO--><figure class="bcover" style="grid-column:1/-1;width:100%;max-width:760px;margin:14px auto;min-width:0"><img src="{pre}{stem}.jpg" srcset="{pre}{stem}.webp 700w, {pre}{stem}.jpg 1200w" '
            f'sizes="(max-width:720px) 100vw, 688px" width="1200" height="675" alt="{alt}" loading="lazy" decoding="async" '
            'style="display:block;width:100%;height:auto;border-radius:14px"></figure><!--/IMGSEO-->')


def before_first_h2(html, fig):
    head, sep, main = html.partition("<main")
    i = main.find("<h2")
    return head + sep + main[:i] + fig + main[i:] if sep and i >= 0 else html


def chart_figure(rel, html, days):
    ml = rel.startswith("ml/")
    m = re.match(r"(?:ml/)?gold-rate-kerala-(\w+)-(\d{4})\.html$", rel)
    if m and m[1] in MONTHS:
        mo, year = MONTHS.index(m[1]), m[2]
        key = f"{year}-{mo:02d}"
        pts = [(f"{k[8:]}/{k[5:7]}", v) for k, v in sorted(days.items()) if k.startswith(key)]
        title, stem = f"{mo:02d}/{year}", f"img/month/gold-rate-kerala-{m[1]}-{year}"
        alt = (f"{MON_ML[mo]} {year}: കേരളത്തിലെ 22 കാരറ്റ് സ്വർണവില ചാർട്ട്" if ml
               else f"Chart of the daily 22K gold rate in Kerala, {calendar.month_name[mo]} {year}")
    elif re.match(r"(?:ml/)?gold-rate-history\.html$", rel):
        by = {}
        for k, v in sorted(days.items()):
            by[k[:7]] = v
        pts = [(f"{k[5:]}/{k[:4]}", v) for k, v in by.items()]
        title, stem = f"{pts[0][0]} – {pts[-1][0]}", "img/month/gold-rate-history-kerala"
        alt = ("കേരളത്തിലെ 22 കാരറ്റ് സ്വർണവിലയുടെ ചരിത്ര ചാർട്ട്" if ml
               else "Chart of the Kerala 22K gold rate since 2025, month by month")
    else:
        return html
    if not pts:
        return html
    chart(stem, pts, title)
    return before_first_h2(html, figure("../" if ml else "", stem, alt))


def primary_image(html):
    """The picture shown in the page body; failing that, the page's own social card (never the generic logo card)."""
    body = re.sub(r"<script.*?</script>", "", html.split("<body", 1)[-1], flags=re.S)
    for tag in re.findall(r"<img [^>]*>", body):
        m = re.search(r'src="(?:\.\./|/)?(img/[^"]+\.(?:jpg|webp))"', tag)
        if m and "'" not in m[1]:
            return BASE + m[1]
    og = re.search(r'property="og:image" content="([^"]+)"', html)
    return og[1] if og and not og[1].endswith("og-image.png") else None


def apply(days):
    os.makedirs(os.path.join(ROOT, "img", "month"), exist_ok=True)
    images = {}
    pats = ("*.html", "blog/*.html", "ml/*.html", "ml/blog/*.html")
    for rel in sorted(os.path.relpath(p, ROOT) for pat in pats for p in glob.glob(os.path.join(ROOT, pat))):
        path = os.path.join(ROOT, rel)
        with open(path, encoding="utf-8") as f:
            old = f.read()
        if "</head>" not in old or re.search(r'name="robots" content="[^"]*noindex', old):
            continue
        html = MARK.sub("", old)
        if rel == "index.html":                      # English home only: the picture carries English wording
            html = html.replace('<section class="blk b-faq', figure("", HOME, HOME_ALT) + '<section class="blk b-faq', 1)
        elif rel in PAGE_ART:
            stem, alt = PAGE_ART[rel]
            fig = figure("../" if rel.startswith("ml/") else "", stem, alt)
            if rel == "ml/index.html":               # home layout: same spot as the English banner
                html = html.replace('<section class="blk b-faq', fig + '<section class="blk b-faq', 1)
            else:
                html = before_first_h2(html, fig)
            if rel == "ml/index.html":
                html = re.sub(r'("primaryImageOfPage":\s*\{"@type":\s*"ImageObject",\s*"url":\s*")[^"]*(")', lambda m: m[1] + BASE + stem + ".jpg" + m[2], html)
            # the same picture for search and for shared links, in place of the generic card
            if rel != "ml/index.html":
                html = re.sub(r'<meta property="og:image(?::[a-z]+)?" content="[^"]*">', "", html)
                html = re.sub(r'<meta name="twitter:image" content="[^"]*">', "", html)
                html = html.replace("</head>", f'<meta property="og:image" content="{BASE}{stem}.jpg"></head>', 1)
        elif rel != "ml/index.html":
            html = chart_figure(rel, html, days)
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        img = primary_image(html)
        if canon and img:
            url = canon[1]
            og = re.search(r'property="og:image" content="([^"]+)"', html)
            extra = ""
            if og and 'name="twitter:image"' not in html:
                extra += f'<meta name="twitter:image" content="{og[1]}">'
            if '"primaryImageOfPage"' not in html:
                node = {"@context": "https://schema.org", "@type": "WebPage", "@id": url + "#webpage", "url": url,
                        "primaryImageOfPage": {"@type": "ImageObject", "url": img}}
                extra += '<script type="application/ld+json">' + json.dumps(node, ensure_ascii=False) + "</script>"
            if extra:
                html = html.replace("</head>", f"<!--IMGSEO-->{extra}<!--/IMGSEO--></head>", 1)
            images[url] = BASE + HOME + ".jpg" if rel == "index.html" else img
        if html != old:
            save(path, html.encode("utf-8"))

    sm = os.path.join(ROOT, "sitemap.xml")
    with open(sm, encoding="utf-8") as f:
        old = f.read()

    def entry(m):
        block = m[0]
        loc = re.search(r"<loc>([^<]+)</loc>", block)[1]
        img = images.get(loc)
        if img and f"<image:loc>{img}</image:loc>" not in block:
            block = block.replace("</url>", f"  <image:image><image:loc>{img}</image:loc></image:image>\n  </url>")
        return block

    new = re.sub(r"<url>.*?</url>", entry, old, flags=re.S)
    if "xmlns:image" not in new:
        new = new.replace("<urlset ", '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" ', 1)
    if new != old:
        save(sm, new.encode("utf-8"))
