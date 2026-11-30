#!/usr/bin/env python3
"""Builds the Kerala Gold Rate logo files. Run by hand after changing the design; the site does not need it.

The mark: a gold coin with a thick orange-gold rim, the map of Kerala pressed into the face and
lettering round the rim (KERALA GOLD RATE on top, 22K • 916 below). Gold and deep green are the colours of the site.

  logo-coin.svg        the full coin with rim lettering (large sizes)
  logo-mark.svg        simplified coin, dark map, no rim text (header, small sizes)
  favicon.svg          simplified coin, bigger map (browser tab)
  logo.svg             simplified coin + name, for light backgrounds
  icon-192.png, icon-512.png            transparent coin (app icon, search-result logo)
  icon-maskable-512.png, apple-touch-icon.png   coin on a green square (no transparency allowed)
  favicon-48.png, og-image.png

Needs Playwright with Chromium (only for the PNG files).
"""
import math
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

DEFS = (
    '<defs>'
    '<linearGradient id="rim" x1=".1" y1=".05" x2=".9" y2=".95"><stop offset="0" stop-color="#FFF4C6"/><stop offset=".35" stop-color="#EBBF55"/>'
    '<stop offset=".7" stop-color="#C48A22"/><stop offset="1" stop-color="#8A5A0F"/></linearGradient>'
    '<radialGradient id="face" cx=".35" cy=".28" r=".95"><stop offset="0" stop-color="#FFEDB0"/><stop offset=".5" stop-color="#EDBF58"/>'
    '<stop offset="1" stop-color="#C58E27"/></radialGradient>'
    '<radialGradient id="dark" cx=".4" cy=".3" r=".9"><stop offset="0" stop-color="#4A3210"/><stop offset="1" stop-color="#1C1105"/></radialGradient>'
    '<linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF3C2"/><stop offset=".5" stop-color="#F0C45C"/>'
    '<stop offset="1" stop-color="#C58A22"/></linearGradient>'
    '<linearGradient id="ring" x1=".1" y1=".05" x2=".9" y2=".95"><stop offset="0" stop-color="#FFC93C"/><stop offset=".55" stop-color="#F5A623"/><stop offset="1" stop-color="#DC8A14"/></linearGradient>'
    '<radialGradient id="facef" cx=".38" cy=".3" r=".95"><stop offset="0" stop-color="#FFE08A"/><stop offset=".6" stop-color="#F6C247"/><stop offset="1" stop-color="#E9A92E"/></radialGradient>'
    '<linearGradient id="glu" gradientUnits="userSpaceOnUse" x1="0" y1="30" x2="0" y2="78"><stop offset="0" stop-color="#FFF3C2"/><stop offset=".5" stop-color="#F0C45C"/>'
    '<stop offset="1" stop-color="#C58A22"/></linearGradient>'
    '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#145240"/><stop offset="1" stop-color="#082B21"/></linearGradient>'
    '</defs>')


def ticks(r1, r2, n, w=.6, col="#7A4E0C", op=.55):
    return '<g stroke="%s" stroke-width="%s" opacity="%s">' % (col, w, op) + "".join(
        '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/>' % (
            50 + r1 * math.cos(a), 50 + r1 * math.sin(a), 50 + r2 * math.cos(a), 50 + r2 * math.sin(a))
        for a in [i * 2 * math.pi / n for i in range(n)]) + "</g>"


def base():
    return ('<circle cx="50" cy="50" r="48" fill="url(#rim)"/>' + ticks(45.2, 48, 120) +
            '<circle cx="50" cy="50" r="44.6" fill="none" stroke="#FFF4C6" stroke-width=".9" opacity=".8"/>'
            '<circle cx="50" cy="50" r="43.4" fill="url(#face)"/>'
            '<circle cx="50" cy="50" r="43.4" fill="none" stroke="#8A5A0F" stroke-width=".9" opacity=".6"/>')


# Approximate outline of Kerala (lon, lat), clockwise from the north-west coast
PTS = [(74.87, 12.79), (74.90, 12.55), (74.95, 12.30), (75.08, 12.10), (75.20, 11.92), (75.38, 11.85), (75.55, 11.68), (75.72, 11.40),
       (75.80, 11.12), (75.92, 10.78), (76.05, 10.55), (76.17, 10.25), (76.24, 9.97), (76.30, 9.65), (76.33, 9.45), (76.45, 9.10),
       (76.55, 8.90), (76.72, 8.73), (76.88, 8.55), (77.00, 8.40), (77.04, 8.22), (77.14, 8.20), (77.22, 8.34), (77.18, 8.55),
       (77.10, 8.72), (77.15, 8.92), (77.22, 9.08), (77.17, 9.27), (77.20, 9.47), (77.24, 9.66), (77.33, 9.84), (77.38, 10.12),
       (77.25, 10.30), (77.02, 10.36), (76.86, 10.46), (76.80, 10.62), (76.88, 10.80), (76.70, 10.92), (76.62, 11.12), (76.55, 11.35),
       (76.45, 11.50), (76.43, 11.64), (76.30, 11.76), (76.12, 11.88), (75.98, 11.96), (75.80, 11.95), (75.70, 12.05), (75.55, 12.15),
       (75.45, 12.35), (75.30, 12.50), (75.15, 12.65), (75.00, 12.76)]


def chaikin(p, n=2):
    for _ in range(n):
        q = []
        for k in range(len(p)):
            a, b = p[k], p[(k + 1) % len(p)]
            q += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        p = q
    return p


def kpath(scale):
    lon0, lat0 = 76.14, 10.48
    return "M" + " L".join("%.2f %.2f" % (50 + (lo - lon0) * .984 * scale, 50 + (lat0 - la) * scale) for lo, la in chaikin(PTS)) + "Z"


SHEEN = ('<path d="M14 36A40 40 0 0 1 50 9" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="2.2" stroke-linecap="round"/>'
         '<path d="M22 28A32 32 0 0 1 40 17" fill="none" stroke="#FFFFFF" stroke-opacity=".3" stroke-width="1.2" stroke-linecap="round"/>')


def flat(map_inner, lettering):
    """Flat coin seen from the front: a thick orange-gold rim band round a lighter gold face."""
    c = ('<circle cx="50" cy="50" r="48" fill="url(#ring)"/><circle cx="50" cy="50" r="47.5" fill="none" stroke="#C9780F" stroke-width=".9" opacity=".8"/>'
         '<circle cx="50" cy="50" r="46.6" fill="none" stroke="#FFE08A" stroke-width=".7" opacity=".65"/>'
         '<circle cx="50" cy="50" r="37.8" fill="url(#facef)"/><circle cx="50" cy="50" r="38.1" fill="none" stroke="#B8740F" stroke-width="1.1" opacity=".8"/>'
         '<circle cx="50" cy="50" r="37.1" fill="none" stroke="#FFE9A6" stroke-width=".7" opacity=".8"/>')
    if lettering:
        f = 'font-family="DejaVu Sans,Arial,sans-serif" font-weight="700" font-size="5.2" letter-spacing="1.3" fill="#6B3F06"'
        c += ('<defs><path id="ta" d="M9 50A41 41 0 0 1 91 50"/><path id="tb" d="M5.3 50A44.7 44.7 0 0 0 94.7 50"/></defs>'
              '<text %s text-anchor="middle"><textPath href="#ta" startOffset="50%%">KERALA GOLD RATE</textPath></text>'
              '<text %s text-anchor="middle"><textPath href="#tb" startOffset="50%%">22K • 916</textPath></text>'
              '<circle cx="7.1" cy="50" r="1.2" fill="#6B3F06"/><circle cx="92.9" cy="50" r="1.2" fill="#6B3F06"/>') % (f, f)
    return c + map_inner


# the coin is turned slightly: its face moves up-left and the reeded edge shows to the lower right
CX, CY, R, K = 44.0, 44.0, 43.2, 9.0   # face centre and radius after scaling, and the thickness (offset) of the coin


def thick(face):
    sc = R / 48.0
    px, py = -math.sqrt(.5), math.sqrt(.5)          # across the edge
    dx, dy = math.sqrt(.5), math.sqrt(.5)           # along the thickness
    a = (CX - R * px, CY - R * py)
    b = (CX + R * px, CY + R * py)
    poly = "M%.2f %.2fL%.2f %.2fL%.2f %.2fL%.2f %.2fZ" % (a[0], a[1], b[0], b[1], b[0] + K, b[1] + K, a[0] + K, a[1] + K)
    shape = '<circle cx="%.2f" cy="%.2f" r="%g"/><path d="%s"/>' % (CX + K, CY + K, R, poly)
    lines = ""
    t = -R + .8
    while t < R:
        h = math.sqrt(max(R * R - t * t, 0))
        x0, y0 = CX + t * px, CY + t * py
        lines += '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/>' % (x0, y0, x0 + K + dx * h, y0 + K + dy * h)
        t += 1.9
    grad = ('<linearGradient id="edg" gradientUnits="userSpaceOnUse" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f">'
            '<stop offset="0" stop-color="#FFD25A"/><stop offset=".3" stop-color="#E39A1E"/><stop offset=".62" stop-color="#9A5A08"/>'
            '<stop offset="1" stop-color="#D98F1A"/></linearGradient>') % (CX - R * px, CY - R * py, CX + R * px, CY + R * py)
    return ('<defs>%s<clipPath id="edc">%s</clipPath></defs><g clip-path="url(#edc)"><rect width="100" height="100" fill="url(#edg)"/>'
            '<g stroke="#5A3304" stroke-width=".6" opacity=".45">%s</g></g>'
            '<g transform="translate(%g %g) scale(%.4f) translate(-50 -50)">%s</g>') % (grad, shape, lines, CX, CY, sc, face)


def pressed_map(scale):
    d = kpath(scale)
    return ('<path d="%s" transform="translate(.7 .8)" fill="#FFF0B8"/><path d="%s" transform="translate(-.5 -.6)" fill="#A86A0C" opacity=".85"/>'
            '<path d="%s" fill="#D39A27"/>') % (d, d, d)


def coin_full():
    return thick(flat(pressed_map(11.6), True))


def coin_simple(big=False):
    return thick(flat('<path d="%s" fill="#8A5508"/>' % kpath(13.4 if big else 12.6), False))


def svg(inner, vb="0 0 100 100", extra=""):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s">%s%s%s</svg>' % (vb, DEFS, extra, inner)


def tile(inner, scale):
    return svg('<rect width="100" height="100" fill="url(#bg)"/><g transform="translate(50 50) scale(%s) translate(-48.5 -48.5)">%s</g>' % (scale, inner))


def lockup():
    body = coin_simple().replace('id="', 'id="')  # ids are shared with the DEFS above
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 72" role="img" aria-label="Kerala Gold Rate">' + DEFS +
            '<g transform="translate(4 4) scale(.64)">' + body + '</g>'
            '<text x="82" y="38" font-family="Georgia,\'Times New Roman\',serif" font-weight="700" font-size="27" fill="#0E3B2E">Kerala Gold Rate</text>'
            '<rect x="83" y="46" width="214" height="2" fill="#C8962E"/><rect x="83" y="50" width="214" height="1" fill="#C8962E" opacity=".6"/>'
            '<text x="83" y="64" font-family="system-ui,Arial,sans-serif" font-size="12.5" fill="#5C7468">keralagoldrates.in</text></svg>')


def write(name, text):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def pngs():
    from playwright.sync_api import sync_playwright
    og = (
        '<body style="margin:0;width:1200px;height:630px;background:radial-gradient(circle at 12% 18%,#3b5a40 0,#0f3b2e 38%,#0f3b2e 70%),#0f3b2e;'
        'position:relative;overflow:hidden;font-family:\'DejaVu Serif\',Georgia,serif;color:#F8EBCB">'
        '<div style="position:absolute;left:70px;top:60px;width:190px;height:190px;filter:drop-shadow(0 10px 22px rgba(0,0,0,.4))">{COIN}</div>'
        '<div style="position:absolute;left:300px;top:76px;font-size:36px;color:#EBCB78;font-family:\'Noto Sans Malayalam\',\'FreeSans\',sans-serif;font-weight:700">ഇന്നത്തെ സ്വർണവില</div>'
        '<div style="position:absolute;left:300px;top:122px;font-size:92px;font-weight:700;line-height:1.05">Kerala Gold<br>Rate Today</div>'
        '<div style="position:absolute;left:80px;top:370px;width:1040px;font-family:\'DejaVu Sans\',sans-serif;font-size:36px;line-height:1.5;color:#A9C4B5">'
        '22K gold price per gram and pavan, daily, monthly and yearly charts, and a buy-or-wait guide.</div>'
        '<div style="position:absolute;left:80px;top:520px;font-family:\'DejaVu Sans\',sans-serif;font-size:28px;font-weight:700">keralagoldrates.in</div>'
        '<div style="position:absolute;left:0;right:0;bottom:0;height:27px;background:repeating-linear-gradient(90deg,#E6C265 0 8px,#B98A2A 8px 16px)"></div></body>'
    ).replace("{COIN}", svg(coin_full()).replace("<svg ", '<svg width="190" height="190" ', 1))
    with sync_playwright() as p:
        b = p.chromium.launch()

        def shot(html, w, h, out):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg.set_content(html)
            pg.screenshot(path=os.path.join(ROOT, out), omit_background=True)
            pg.close()

        def square(s, size, out):
            shot('<body style="margin:0;background:transparent">%s</body>' % s.replace("<svg ", '<svg width="%d" height="%d" ' % (size, size), 1), size, size, out)

        square(svg(coin_simple()), 192, "icon-192.png")
        square(svg(coin_simple()), 512, "icon-512.png")
        square(tile(coin_simple(), .66), 512, "icon-maskable-512.png")
        square(tile(coin_simple(), .8), 180, "apple-touch-icon.png")
        square(svg(coin_simple(big=True)), 48, "favicon-48.png")
        shot(og, 1200, 630, "og-image.png")
        b.close()


if __name__ == "__main__":
    write("logo-coin.svg", svg(coin_full()))
    write("logo-mark.svg", svg(coin_simple()))
    write("favicon.svg", svg(coin_simple(big=True)))
    write("logo.svg", lockup())
    pngs()
    print("logo files written")
