"""Regenerates every logo asset from logo-source.png (transparent 512x512 gold coin).
Run: python3 make_logo.py   (needs Pillow and Playwright for og-image.png)"""
import base64, io, os
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = Image.open(os.path.join(ROOT, "logo-source.png")).convert("RGBA")


def png_bytes(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


def uri(size):
    im = SRC if size == 512 else SRC.resize((size, size), Image.LANCZOS)
    return "data:image/png;base64," + base64.b64encode(png_bytes(im)).decode()


def glint(uid):
    """Soft light band that sweeps across the coin only (masked by the coin's own shape)."""
    return (
        f'<image id="i{uid}" href="{{U}}" width="512" height="512"/><mask id="m{uid}"><use href="#i{uid}"/></mask>'
        f'<linearGradient id="g{uid}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    ), (
        f'<g mask="url(#m{uid})"><rect x="-160" y="-80" width="90" height="680" fill="url(#g{uid})" transform="rotate(18 256 256)">'
        '<animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;0 0;760 0;760 0" '
        'keyTimes="0;.15;.5;1" dur="5s" repeatCount="indefinite"/></rect></g>'
    )


def coin_svg(size, spin, label="Kerala Gold Rate"):
    defs, sweep = glint("a")
    img = '<use href="#ia"/>'
    body = img + sweep
    if spin:
        body = ('<g transform="translate(256 256)"><animateTransform attributeName="transform" type="scale" additive="sum" '
                'values="1 1;1 1;.04 1;1 1;1 1" keyTimes="0;.6;.75;.9;1" dur="6s" repeatCount="indefinite"/>'
                f'<g transform="translate(-256 -256)">{body}</g></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="{label}">'
            f'<defs>{defs.replace("{U}", uri(size))}</defs>{body}</svg>\n')


def still_svg(size):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><image href="{uri(size)}" width="512" height="512"/></svg>\n')


def write(name, text):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write(text)


def coin(size):
    return SRC.resize((size, size), Image.LANCZOS)


def tile(size, scale, bg=(15, 59, 46, 255)):
    t = Image.new("RGBA", (size, size), bg)
    c = int(size * scale)
    k = coin(c)
    if c > size:                       # coin larger than the tile: crop to the centre
        o = (c - size) // 2
        k = k.crop((o, o, o + size, o + size))
        c = size
    t.alpha_composite(k, ((size - c) // 2, (size - c) // 2))
    return t


def _rim():
    """Average colour of the coin's outer rim (first opaque pixels on the centre row), used for the corners outside a round mask."""
    px = [SRC.getpixel((x, 256)) for x in range(0, 40)]
    solid = [p for p in px if p[3] > 250][3:9]
    return tuple(sum(p[i] for p in solid) // len(solid) for i in range(3)) + (255,)


RIM = _rim()


def lockup():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 72" role="img" aria-label="Kerala Gold Rate">'
            f'<image href="{uri(192)}" x="4" y="4" width="64" height="64"/>'
            '<text x="82" y="38" font-family="Georgia,\'Times New Roman\',serif" font-weight="700" font-size="27" fill="#0E3B2E">Kerala Gold Rate</text>'
            '<rect x="83" y="46" width="214" height="2" fill="#C8962E"/><rect x="83" y="50" width="214" height="1" fill="#C8962E" opacity=".6"/>'
            '<text x="83" y="64" font-family="system-ui,Arial,sans-serif" font-size="12.5" fill="#5C7468">keralagoldrates.in</text></svg>\n')


def og():
    from playwright.sync_api import sync_playwright
    html = (
        '<body style="margin:0;width:1200px;height:630px;background:radial-gradient(circle at 12% 18%,#3b5a40 0,#0f3b2e 38%,#0f3b2e 70%),#0f3b2e;'
        'position:relative;overflow:hidden;font-family:\'DejaVu Serif\',Georgia,serif;color:#F8EBCB">'
        f'<img src="{uri(512)}" style="position:absolute;left:70px;top:60px;width:190px;height:190px;filter:drop-shadow(0 10px 22px rgba(0,0,0,.4))">'
        '<div style="position:absolute;left:300px;top:76px;font-size:36px;color:#EBCB78;font-family:\'Noto Sans Malayalam\',\'FreeSans\',sans-serif;font-weight:700">ഇന്നത്തെ സ്വർണവില</div>'
        '<div style="position:absolute;left:300px;top:122px;font-size:92px;font-weight:700;line-height:1.05">Kerala Gold<br>Rate Today</div>'
        '<div style="position:absolute;left:80px;top:370px;width:1040px;font-family:\'DejaVu Sans\',sans-serif;font-size:36px;line-height:1.5;color:#A9C4B5">'
        '22K gold price per gram and pavan, daily, monthly and yearly charts, and a buy-or-wait guide.</div>'
        '<div style="position:absolute;left:80px;top:520px;font-family:\'DejaVu Sans\',sans-serif;font-size:28px;font-weight:700">keralagoldrates.in</div>'
        '<div style="position:absolute;left:0;right:0;bottom:0;height:27px;background:repeating-linear-gradient(90deg,#E6C265 0 8px,#B98A2A 8px 16px)"></div></body>')
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        pg.set_content(html)
        pg.screenshot(path=os.path.join(ROOT, "og-image.png"))
        b.close()


if __name__ == "__main__":
    write("logo-coin.svg", coin_svg(384, spin=True))      # animated: turns + glint sweep
    write("logo-mark.svg", coin_svg(112, spin=False))     # header/brand: glint sweep (page CSS adds the turn)
    write("favicon.svg", still_svg(96))
    write("logo.svg", lockup())
    coin(192).save(os.path.join(ROOT, "icon-192.png"), optimize=True)
    coin(512).save(os.path.join(ROOT, "icon-512.png"), optimize=True)
    # maskable (launcher / start-up icon): the whole round coin, 66% wide, on the same green as the start-up screen,
    # so the system start-up screen shows only the coin (no gold square) and matches the round coin shown after it
    _c = coin(512).convert("RGBA")
    _bg = Image.new("RGBA", (512, 512), (14, 59, 46, 255))
    _d = int(512 * 0.66)
    _c = _c.resize((_d, _d), Image.LANCZOS)
    _bg.paste(_c, ((512 - _d) // 2, (512 - _d) // 2), _c)
    _bg.save(os.path.join(ROOT, "icon-maskable-512.png"), optimize=True)
    tile(180, 1.04, RIM).convert("RGB").save(os.path.join(ROOT, "apple-touch-icon.png"), optimize=True)
    coin(48).save(os.path.join(ROOT, "favicon-48.png"), optimize=True)
    og()
    print("logo files written")
