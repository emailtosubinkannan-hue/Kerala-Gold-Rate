"""Daily rate-card images (1200x630 JPEG): img/rate-kerala.jpg and img/rate-<district>.jpg.
Used as og:image / twitter:image, as a visible image on district pages (Google Images) and in the image sitemap.
Needs Pillow. Output is deterministic, so git only sees a change when the rate or date changes."""
import os
import ratecalc as rc
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 630
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _inr(n):
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def _font(name, size):
    return ImageFont.truetype(os.path.join(ROOT, "fonts", f"Inter-{name}.otf"), size)


def _bg():
    im = Image.new("RGB", (W, H), (14, 59, 46))
    px = im.load()
    for y in range(H):
        for x in range(0, W):
            t = min(1.0, (((x - 180) ** 2 + (y - 120) ** 2) ** 0.5) / 900)
            px[x, y] = (int(48 - 34 * t), int(86 - 27 * t), int(62 - 16 * t))
    d = ImageDraw.Draw(im)
    for i in range(0, W, 24):
        d.rectangle([i, H - 18, i + 11, H], fill=(201, 152, 58))
        d.rectangle([i + 12, H - 18, i + 23, H], fill=(236, 206, 125))
    return im


_CACHE = {}


def card(name, rate, r18, date, prev):
    key = (name, rate, r18, date, prev)
    if key in _CACHE:
        return _CACHE[key]
    im = _bg()
    d = ImageDraw.Draw(im)
    coin = Image.open(os.path.join(ROOT, "icon-512.png")).convert("RGBA").resize((150, 150), Image.LANCZOS)
    im.paste(coin, (70, 60), coin)
    y, m, dd = date.split("-")
    dl = f"{int(dd)} {MONTHS[int(m) - 1]} {y}"
    cream, gold, soft = (250, 236, 208), (236, 206, 125), (170, 196, 184)
    title = f"{name} Gold Rate Today" if name != "Kerala" else "Kerala Gold Rate Today"
    d.text((250, 70), title, font=_font("Bold", 56), fill=cream)
    d.text((250, 142), f"{dl}  |  22K 916 gold, AKGSMA board rate", font=_font("Medium", 27), fill=soft)
    d.text((70, 262), "1 PAVAN (8 g) 22K", font=_font("SemiBold", 28), fill=gold)
    d.text((66, 296), f"₹{_inr(rate * 8)}", font=_font("Bold", 150), fill=cream)
    if prev:
        diff = (rate - prev) * 8
        txt = ("Up" if diff > 0 else "Down") + f" ₹{_inr(abs(diff))} per pavan vs yesterday" if diff else "Same as yesterday"
        d.text((72, 474), txt, font=_font("SemiBold", 28), fill=(143, 221, 164) if diff >= 0 else (244, 156, 140))
    chips = [("22K per gram", rate), ("24K per gram", rc.gram(rate, 24)), ("18K per gram", r18 or rc.gram(rate, 18))]
    x = 720
    for i, (lab, val) in enumerate(chips):
        top = 262 + i * 100
        d.rounded_rectangle([x, top, x + 410, top + 84], 18, fill=(22, 74, 58), outline=(201, 152, 58), width=2)
        d.text((x + 24, top + 14), lab, font=_font("Medium", 22), fill=soft)
        d.text((x + 24, top + 38), f"₹{_inr(val)}", font=_font("Bold", 36), fill=cream)
    d.text((72, 540), "keralagoldrates.in", font=_font("SemiBold", 30), fill=gold)
    _CACHE[key] = im
    return im


def make_all(data, cities):
    """cities: iterable of (slug, English name). Returns True if any file changed."""
    today = data["today"]
    rate = next((today[k] for k in ("e", "a", "m") if today.get(k)), None)
    if not rate:
        return False
    days = data.get("days", {})
    prev = None
    for k in sorted(days):
        if k < today["date"]:
            prev = days[k]
    os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
    changed = False
    for slug, name in [("kerala", "Kerala")] + list(cities):
        p = os.path.join(ROOT, "img", f"rate-{slug}.jpg")
        import io
        b = io.BytesIO()
        card(name, rate, today.get("r18"), today["date"], prev).save(b, "JPEG", quality=84, optimize=True, subsampling=0)
        data_b = b.getvalue()
        try:
            same = open(p, "rb").read() == data_b
        except OSError:
            same = False
        if not same:
            open(p, "wb").write(data_b); changed = True
    return changed
