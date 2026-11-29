#!/usr/bin/env python3
"""Builds the Kerala Gold Rate logo files. Run by hand after changing the design; the site does not need it.

The mark: a gold coin with a rupee sign on a dark centre, a reeded edge and lettering round the rim
(KERALA GOLD RATE on top, 22K • 916 below). Gold and deep green are the colours of the site.

  logo-coin.svg        the full coin with rim lettering (large sizes)
  logo-mark.svg        simplified coin, no rim text (header, small sizes)
  favicon.svg          simplified coin, bigger rupee sign (browser tab)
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


def rupee(scale):
    """The rupee sign drawn as paths, so it looks the same on every device (no font needed)."""
    return ('<g transform="translate(50 50) scale(%g) translate(-50 -54)" fill="none" stroke="url(#glu)" stroke-width="4.8" stroke-linejoin="round">'
            '<path d="M34 33.5H66M34 44H66" stroke-linecap="butt"/>'
            '<path d="M38 33.5H49C64 33.5 64 54 49 54H38" stroke-linecap="butt"/>'
            '<path d="M39 54L58 75.5" stroke-linecap="round"/></g>') % scale


SHEEN = ('<path d="M14 36A40 40 0 0 1 50 9" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="2.2" stroke-linecap="round"/>'
         '<path d="M22 28A32 32 0 0 1 40 17" fill="none" stroke="#FFFFFF" stroke-opacity=".3" stroke-width="1.2" stroke-linecap="round"/>')


def coin_full():
    f = 'font-family="DejaVu Sans,Arial,sans-serif" font-weight="700" font-size="6.4" letter-spacing="1.5" fill="#5A3A08"'
    return (base() +
            '<defs><path id="ta" d="M15.2 50A34.8 34.8 0 0 1 84.8 50"/><path id="tb" d="M10.4 50A39.6 39.6 0 0 0 89.6 50"/></defs>'
            '<text %s text-anchor="middle"><textPath href="#ta" startOffset="50%%">KERALA GOLD RATE</textPath></text>'
            '<text %s text-anchor="middle"><textPath href="#tb" startOffset="50%%">22K • 916</textPath></text>'
            '<circle cx="12.8" cy="50" r="1.5" fill="#5A3A08"/><circle cx="87.2" cy="50" r="1.5" fill="#5A3A08"/>'
            '<circle cx="50" cy="50" r="30.5" fill="url(#dark)"/><circle cx="50" cy="50" r="30.5" fill="none" stroke="url(#gl)" stroke-width="1.6"/>'
            '<circle cx="50" cy="50" r="26.8" fill="none" stroke="#C58A22" stroke-width=".8" stroke-dasharray="1.6 2.2" opacity=".9"/>'
            + ticks(21, 25, 36, .8, "#C58A22", .55) + rupee(.82) + SHEEN) % (f, f)


def coin_simple(big=False):
    """No rim text and fewer details, so it stays clear at 16-48 px."""
    r = 33 if big else 31
    return (base() +
            '<circle cx="50" cy="50" r="%g" fill="url(#dark)"/><circle cx="50" cy="50" r="%g" fill="none" stroke="url(#gl)" stroke-width="2.2"/>' % (r, r)
            + rupee(1.0 if big else .92) + SHEEN)


def svg(inner, vb="0 0 100 100", extra=""):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s">%s%s%s</svg>' % (vb, DEFS, extra, inner)


def tile(inner, scale):
    return svg('<rect width="100" height="100" fill="url(#bg)"/><g transform="translate(50 50) scale(%s) translate(-50 -50)">%s</g>' % (scale, inner))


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
