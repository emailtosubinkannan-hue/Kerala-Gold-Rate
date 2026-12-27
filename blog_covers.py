"""Branded cover images for the blog, drawn with Pillow from the site's own colours, fonts and saved data.
Each post gets img/blog/<slug>.jpg (1200x630, used as og:image and on the post) and <slug>.webp (600x315 thumbnail for the index).
Covers are only drawn when missing (or with force=True), so the daily refresh never rewrites them."""
import math
import os

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "img", "blog")
W, H, S = 1200, 630, 2           # final size and 2x supersampling
GREEN, GREEN2 = (14, 59, 46), (6, 36, 25)
GOLD, GOLD2, INK = (200, 150, 46), (235, 203, 120), (246, 235, 203)
MUTE = (169, 196, 181)


def _f(name, size):
    return ImageFont.truetype(os.path.join(ROOT, "fonts", name), size * S)


def _base():
    img = Image.new("RGB", (W * S, H * S), GREEN)
    px = ImageDraw.Draw(img)
    for y in range(H * S):                      # soft vertical gradient
        t = y / (H * S)
        px.line([(0, y), (W * S, y)], fill=tuple(int(GREEN[i] * (1 - t) + GREEN2[i] * t) for i in range(3)))
    glow = Image.new("RGB", img.size, (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([(W * 0.55 * S, -H * 0.3 * S), (W * 1.2 * S, H * 0.9 * S)], fill=(60, 52, 18))
    glow = glow.filter(ImageFilter.GaussianBlur(120 * S))
    img = Image.composite(Image.blend(img, glow, 0.55), img, Image.new("L", img.size, 255))
    d = ImageDraw.Draw(img)
    for x in range(-H, W, 46):                  # faint diagonal zari lines on the right
        d.line([((x + 620) * S, H * S), ((x + 620 + H) * S, 0)], fill=(22, 74, 58), width=1 * S)
    d.rectangle([(26 * S, 26 * S), ((W - 26) * S, (H - 26) * S)], outline=GOLD, width=3 * S)
    d.rectangle([(36 * S, 36 * S), ((W - 36) * S, (H - 36) * S)], outline=(120, 92, 32), width=1 * S)
    return img, d


def _wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw * S:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def _text(d, title, tag):
    d.rounded_rectangle([(72 * S, 78 * S), ((72 + 22 + int(d.textlength(tag, font=_f("Inter-SemiBold.otf", 22)) / S)) * S, 120 * S)],
                        radius=21 * S, fill=GOLD)
    d.text((83 * S, 99 * S), tag, font=_f("Inter-SemiBold.otf", 22), fill=GREEN2, anchor="lm")
    size = 62
    while True:
        f = _f("Inter-Bold.otf", size)
        lines = _wrap(d, title, f, 590)
        if len(lines) <= 4 and all(d.textlength(l, font=f) <= 590 * S for l in lines):
            break
        size -= 2
    y = 160
    for l in lines:
        d.text((72 * S, y * S), l, font=f, fill=INK)
        y += int(size * 1.16)
    d.line([(72 * S, 540 * S), (112 * S, 540 * S)], fill=GOLD2, width=3 * S)
    d.text((72 * S, 574 * S), "keralagoldrates.in", font=_f("Inter-SemiBold.otf", 26), fill=GOLD2, anchor="lm")
    d.text((72 * S, 508 * S), "Kerala Gold Rates Research Team", font=_f("Inter-Medium.otf", 21), fill=MUTE, anchor="lm")


def _coin(d, cx, cy, r, glyph="₹", thick=14):
    for i in range(thick, 0, -1):               # coin edge
        d.ellipse([((cx - r) * S, (cy - r * .42 + i) * S), ((cx + r) * S, (cy + r * .42 + i) * S)], fill=(150, 108, 28))
    d.ellipse([((cx - r) * S, (cy - r * .42) * S), ((cx + r) * S, (cy + r * .42) * S)], fill=GOLD2, outline=GOLD, width=3 * S)
    d.ellipse([((cx - r * .78) * S, (cy - r * .32) * S), ((cx + r * .78) * S, (cy + r * .32) * S)], outline=GOLD, width=2 * S)
    if glyph:
        d.text((cx * S, (cy - 3) * S), glyph, font=_f("Inter-Bold.otf", int(r * .5)), fill=(120, 86, 18), anchor="mm")


def _hallmark(d):
    cx, cy = 900, 300
    d.ellipse([((cx - 190) * S, (cy - 190) * S), ((cx + 190) * S, (cy + 190) * S)], fill=(18, 72, 56), outline=GOLD, width=4 * S)
    d.ellipse([((cx - 160) * S, (cy - 160) * S), ((cx + 160) * S, (cy + 160) * S)], fill=GOLD2)
    d.ellipse([((cx - 140) * S, (cy - 140) * S), ((cx + 140) * S, (cy + 140) * S)], outline=GOLD, width=3 * S)
    d.text((cx * S, (cy - 18) * S), "916", font=_f("Inter-Bold.otf", 110), fill=(26, 66, 50), anchor="mm")
    d.text((cx * S, (cy + 68) * S), "22 CARAT", font=_f("Inter-SemiBold.otf", 30), fill=(120, 86, 18), anchor="mm")
    d.rounded_rectangle([((cx - 150) * S, (cy + 170) * S), ((cx + 150) * S, (cy + 236) * S)], radius=14 * S, fill=INK, outline=GOLD, width=3 * S)
    d.text(((cx - 126) * S, (cy + 203) * S), "HUID", font=_f("Inter-Bold.otf", 32), fill=(26, 66, 50), anchor="lm")
    for i in range(6):
        d.ellipse([((cx - 20 + i * 26 - 6) * S, (cy + 197) * S), ((cx - 20 + i * 26 + 8) * S, (cy + 211) * S)], fill=GOLD)


def _chart(d, series, hi, lo):
    """series: list of (label, value); draws a line with area fill and the peak and low marked."""
    x0, x1, y0, y1 = 640, 1120, 150, 470
    vals = [v for _, v in series]
    vmin, vmax = min(vals) - 250, max(vals) + 250
    pts = [(x0 + (x1 - x0) * i / (len(vals) - 1), y1 - (v - vmin) / (vmax - vmin) * (y1 - y0)) for i, v in enumerate(vals)]
    for k in range(5):
        y = y0 + (y1 - y0) * k / 4
        d.line([(x0 * S, y * S), (x1 * S, y * S)], fill=(30, 84, 66), width=1 * S)
    area = [(x0 * S, y1 * S)] + [(x * S, y * S) for x, y in pts] + [(x1 * S, y1 * S)]
    d.polygon(area, fill=(40, 70, 40))
    d.line([(x * S, y * S) for x, y in pts], fill=GOLD2, width=5 * S, joint="curve")
    mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    full = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    lab = lambda i: f"{int(series[i][0][8:10])} {mon[int(series[i][0][5:7]) - 1]}"
    for tag, idx, up in ((lab(len(vals) - 1 - vals[::-1].index(hi)), len(vals) - 1 - vals[::-1].index(hi), True), (lab(vals.index(lo)), vals.index(lo), False)):
        x, y = pts[idx]
        d.ellipse([((x - 9) * S, (y - 9) * S), ((x + 9) * S, (y + 9) * S)], fill=INK, outline=GOLD, width=3 * S)
        val = f"₹{(hi if up else lo):,}"
        bx = min(x - 70 if up else x - 20, x1 - 150)
        by = y - 58 if up else y + 22
        d.rounded_rectangle([(bx * S, by * S), ((bx + 150) * S, (by + 40) * S)], radius=10 * S, fill=INK)
        d.text(((bx + 75) * S, (by + 20) * S), val, font=_f("Inter-Bold.otf", 24), fill=(26, 66, 50), anchor="mm")
        d.text(((bx + 75) * S, (by + (58 if not up else -16)) * S), tag, font=_f("Inter-Medium.otf", 19), fill=MUTE, anchor="mm")
    d.text((x0 * S, (y1 + 44) * S), ("22K per gram, " + ("" if series[0][0][:7] != series[-1][0][:7] else full[int(series[0][0][5:7]) - 1] + " ") + series[0][0][:4]), font=_f("Inter-Medium.otf", 21), fill=MUTE, anchor="lm")


def _coins(d):
    _coin(d, 900, 430, 150, "")
    _coin(d, 900, 360, 150, "")
    _coin(d, 900, 290, 150, "")
    _coin(d, 900, 220, 150, "₹", thick=16)
    d.text((900 * S, 540 * S), "", font=_f("Inter-Bold.otf", 20), fill=MUTE, anchor="mm")


def make(slug, title, tag, motif, series=None):
    os.makedirs(OUT, exist_ok=True)
    img, d = _base()
    _text(d, title, tag)
    if motif == "hallmark":
        _hallmark(d)
    elif motif == "chart" and series:
        vals = [v for _, v in series]
        _chart(d, series, max(vals), min(vals))
    else:
        _coins(d)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(os.path.join(OUT, slug + ".jpg"), quality=86, optimize=True, progressive=True)
    img.resize((600, 315), Image.LANCZOS).save(os.path.join(OUT, slug + ".webp"), quality=80, method=6)


def ensure(slug, title, tag, motif, series=None, force=False):
    if force or not (os.path.exists(os.path.join(OUT, slug + ".jpg")) and os.path.exists(os.path.join(OUT, slug + ".webp"))):
        make(slug, title, tag, motif, series)
        return True
    return False
