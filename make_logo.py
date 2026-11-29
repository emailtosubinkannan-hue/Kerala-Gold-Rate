#!/usr/bin/env python3
"""Builds the Kerala Gold Rate logo files. Run by hand after changing the design; the site does not need it.

The mark: a gold coin with a K, ringed by eight beads. Eight grams make one pavan, the unit Kerala buys gold in.
Deep green and gold are the colours of the site (and of a kasavu border).

  logo-mark.svg   the full mark (rounded square)
  favicon.svg     simplified mark for tiny sizes (no beads, bigger coin)
  logo.svg        mark + name, for light backgrounds
  icon-192.png, icon-512.png, icon-maskable-512.png, apple-touch-icon.png, favicon-48.png, og-image.png

Needs Playwright with Chromium (only for the PNG files).
"""
import math
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

DEFS = ('<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#145240"/>'
        '<stop offset="1" stop-color="#082B21"/></linearGradient>'
        '<radialGradient id="g" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#FBE9AE"/>'
        '<stop offset=".55" stop-color="#E2B04A"/><stop offset="1" stop-color="#B07A1C"/></radialGradient></defs>')
K = ('<path d="M25 22.5v19M25 33l11.5-10.5M28.6 30.2 38 41.5" fill="none" stroke="#0B3226" stroke-width="4.6" '
     'stroke-linecap="round" stroke-linejoin="round"/>')


def beads():
    return "".join('<circle cx="%.2f" cy="%.2f" r="2.5" fill="url(#g)"/>' % (
        32 + 26 * math.cos(math.radians(a)), 32 + 26 * math.sin(math.radians(a))) for a in range(-90, 270, 45))


def mark(kind="round", scale=1.0, uid=""):
    """kind: round (rounded square), full (square, for maskable/iOS), bare (no background)."""
    bg = {"round": '<rect width="64" height="64" rx="14" fill="url(#bg)"/>',
          "full": '<rect width="64" height="64" fill="url(#bg)"/>', "bare": ""}[kind]
    body = beads() + '<circle cx="32" cy="32" r="19.5" fill="url(#g)"/>' \
        '<circle cx="32" cy="32" r="16" fill="none" stroke="#9A6A14" stroke-width="1.2" opacity=".7"/>' + K
    if scale != 1.0:
        body = '<g transform="translate(32 32) scale(%s) translate(-32 -32)">%s</g>' % (scale, body)
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">%s%s%s</svg>' % (DEFS, bg, body)


def favicon():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' + DEFS +
            '<rect width="64" height="64" rx="14" fill="url(#bg)"/><circle cx="32" cy="32" r="26" fill="url(#g)"/>'
            '<circle cx="32" cy="32" r="21.5" fill="none" stroke="#9A6A14" stroke-width="1.6" opacity=".6"/>'
            '<path d="M24 20v24M24 32.5l14-12.5M28.5 29.2 40 44" fill="none" stroke="#0B3226" stroke-width="6" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def lockup():
    inner = mark("round").replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">', "").replace("</svg>", "")
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 72" role="img" aria-label="Kerala Gold Rate">'
            '<g transform="translate(4 4)">' + inner + '</g>'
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
        '<div style="position:absolute;left:80px;top:70px;width:170px;height:170px;filter:drop-shadow(0 10px 20px rgba(0,0,0,.35))">{MARK}</div>'
        '<div style="position:absolute;left:290px;top:76px;font-size:36px;color:#EBCB78;font-family:\'Noto Sans Malayalam\',sans-serif;font-weight:700">ഇന്നത്തെ സ്വർണവില</div>'
        '<div style="position:absolute;left:290px;top:122px;font-size:92px;font-weight:700;line-height:1.05">Kerala Gold<br>Rate Today</div>'
        '<div style="position:absolute;left:80px;top:370px;width:1040px;font-family:\'DejaVu Sans\',sans-serif;font-size:36px;line-height:1.5;color:#A9C4B5">'
        '22K gold price per gram and pavan, daily, monthly and yearly charts, and a buy-or-wait guide.</div>'
        '<div style="position:absolute;left:80px;top:520px;font-family:\'DejaVu Sans\',sans-serif;font-size:28px;font-weight:700">keralagoldrates.in</div>'
        '<div style="position:absolute;left:0;right:0;bottom:0;height:27px;background:repeating-linear-gradient(90deg,#E6C265 0 8px,#B98A2A 8px 16px)"></div></body>'
    ).replace("{MARK}", mark("round"))
    with sync_playwright() as p:
        b = p.chromium.launch()

        def shot(html, w, h, out, scale=1):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
            pg.set_content(html)
            pg.screenshot(path=os.path.join(ROOT, out), omit_background=True)
            pg.close()

        def tile(svg, size, out, bg="transparent"):
            html = '<body style="margin:0;background:%s">%s</body>' % (
                bg, svg.replace("<svg ", '<svg width="%d" height="%d" ' % (size, size), 1))
            shot(html, size, size, out)

        tile(mark("round"), 192, "icon-192.png")
        tile(mark("round"), 512, "icon-512.png")
        tile(mark("full", 0.82), 512, "icon-maskable-512.png")
        tile(mark("full", 0.9), 180, "apple-touch-icon.png")
        tile(favicon(), 48, "favicon-48.png")
        shot(og, 1200, 630, "og-image.png")
        b.close()


if __name__ == "__main__":
    write("logo-mark.svg", mark("round"))
    write("favicon.svg", favicon())
    write("logo.svg", lockup())
    pngs()
    print("logo files written")
