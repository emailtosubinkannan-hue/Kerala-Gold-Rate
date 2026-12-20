"""Daily Instagram Story (a 9:16 picture that disappears after 24 hours), published after the morning rate arrives.
The carousel post (POST_CAROUSEL=1) and the Reel (POST_REEL=1) are switched off unless you turn them on.

    python daily_post.py --check            exit 0 and print go=true/false (is it time, is there a new rate, secrets set?)
    python daily_post.py                    build, host on the website, wait for 10:00 India time, publish
    python daily_post.py --dry-run          build only; nothing is committed or published
    python daily_post.py --force            ignore "already posted today"
    python daily_post.py --token-test       check that the Instagram token works (prints the account name only)

Secrets (GitHub): IG_ACCESS_TOKEN, IG_USER_ID.  Optional: IG_API_HOST (default graph.instagram.com),
IG_API_VERSION (default v23.0), REEL_VARIANT (female or male, default female).
"""
import base64, datetime as dt, io, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
import ratecalc as rc

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
SITE = "https://keralagoldrates.in"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
PUBLISH_FROM = (10, 0)            # India time: never publish before this
BUILD_FROM = (9, 50)              # India time: start building from here
STATE = "social/posted.json"
WITH_REEL = os.environ.get("POST_REEL") == "1"   # the Reel is off unless POST_REEL=1
WITH_CAROUSEL = os.environ.get("POST_CAROUSEL") == "1"   # the feed carousel is off unless POST_CAROUSEL=1
ITEMS = ["story"] + (["carousel"] if WITH_CAROUSEL else []) + (["reel"] if WITH_REEL else [])
# 28 tags (Instagram allows 30): the daily rate searches, gold purity, Kerala cities and the Gulf Malayali audience, plus Malayalam tags
HASHTAGS = ("#goldrate #goldratetoday #todaygoldrate #keralagoldrate #goldratekerala #keralagoldratetoday #goldrateinkerala "
            "#pavan #pavangoldrate #22kgold #24kgold #916gold #goldprice #goldpricetoday #gold #goldjewellery #goldmarket "
            "#kerala #malayali #malayalam #pravasi #gulfmalayali #thrissur #kochi #kozhikode #trivandrum "
            "#സ്വർണവില #ഇന്നത്തെസ്വർണവില")
HOST = os.environ.get("IG_API_HOST") or "graph.instagram.com"
VER = os.environ.get("IG_API_VERSION") or "v23.0"
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
IGID = os.environ.get("IG_USER_ID", "")
VARIANT = (os.environ.get("REEL_VARIANT") or "female").lower()


def now_ist():
    return dt.datetime.now(IST)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def inr(n):
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def last_slot(o):
    return (o.get("e") or o.get("a") or o.get("m") or 0) if o else 0


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def save_state(st):
    os.makedirs("social", exist_ok=True)
    json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1, sort_keys=True)


def rates():
    d = json.load(open("data.json", encoding="utf-8"))
    t = d.get("today") or {}
    sl = d.get("slots") or {}
    prev = 0
    for k in sorted(sl, reverse=True):
        if k < (t.get("date") or ""):
            prev = last_slot(sl[k])
            break
    return t, last_slot(t) or last_slot(sl.get(t.get("date"), {})), prev


def gate(force=False, need_secrets=True):
    """(go, reason)"""
    n = now_ist()
    today = n.date().isoformat()
    t, g, prev = rates()
    if need_secrets and not (TOKEN and IGID):
        return False, "IG_ACCESS_TOKEN / IG_USER_ID are not set yet"
    if t.get("date") != today or not t.get("m"):
        return False, f"the morning rate for {today} is not on the site yet"
    if (n.hour, n.minute) < BUILD_FROM and not force:
        return False, "too early (starts 09:50 India time)"
    done = load_state().get(today, {})
    if all(k in done for k in ITEMS) and not force:
        return False, "today is already posted"
    return True, "ok"


# ------------------------------------------------------------------ build
def build_pictures(day):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8611", "--directory", ROOT],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    caps = {}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 540, "height": 900})
            pg.goto("http://127.0.0.1:8611/post.html")
            pg.wait_for_timeout(2500)
            for key, tab, name in [("today", "#t1", "today-royal"), ("pavan", "#t2", "pavan-list-royal"), ("30days", "#t3", "30-days-royal")]:
                pg.click("#s2")
                pg.click(tab)
                pg.wait_for_timeout(900)
                data = pg.evaluate("document.getElementById('cv').toDataURL('image/png')")
                im = Image.open(io.BytesIO(base64.b64decode(data.split(",")[1]))).convert("RGB")
                fn = f"social/kerala-gold-rate-{name}-{day}.jpg"
                im.save(fn, quality=92)
                caps[key] = pg.evaluate("document.getElementById('cap').value").strip()
                log("picture", fn, im.size)
            b.close()
    finally:
        srv.terminate()
    return caps


COVER_HTML = """<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1920px;overflow:hidden;font-family:"Manjari","Noto Sans Malayalam","Noto Sans","DejaVu Sans",sans-serif;color:#fbefcf;
background:radial-gradient(900px 800px at 50% 38%,#7a2a2f 0,transparent 62%),linear-gradient(175deg,#4b161c,#240a0e 75%)}
.brand{position:absolute;top:290px;left:0;right:0;text-align:center;font-size:44px;font-weight:700;color:#e5b93e;letter-spacing:1px}
.ml{position:absolute;top:350px;left:40px;right:40px;text-align:center;font-size:108px;font-weight:700;line-height:1.35;color:#f6d77a;text-shadow:0 4px 30px rgba(229,185,62,.35)}
.en{position:absolute;top:690px;left:0;right:0;text-align:center;font-size:44px;color:#e9d7a8}
.coin{position:absolute;left:170px;top:780px;width:740px;height:740px;border-radius:50%;
background:radial-gradient(circle at 35% 28%,#fff0a8,#ebc45a 38%,#c8962e 70%,#a87714);box-shadow:0 30px 90px rgba(0,0,0,.55),inset 0 0 0 14px rgba(255,240,170,.35)}
.coin:before{content:"";position:absolute;inset:50px;border-radius:50%;border:6px solid rgba(90,59,4,.55)}
.k{position:absolute;top:200px;left:0;right:0;text-align:center;font:700 50px "DejaVu Sans",sans-serif;color:#5a3b04}
.p{position:absolute;top:275px;left:0;right:0;text-align:center;font:800 128px "DejaVu Sans",sans-serif;color:#3d2603;letter-spacing:-2px}
.u{position:absolute;top:470px;left:0;right:0;text-align:center;font:600 44px "DejaVu Sans",sans-serif;color:#5a3b04}
.chip{position:absolute;top:1555px;left:0;right:0;text-align:center}
.chip span{display:inline-block;padding:18px 44px;border-radius:60px;font:700 46px "DejaVu Sans",sans-serif;background:rgba(0,0,0,.35);border:3px solid __CHIPC__;color:__CHIPC__}
.date{position:absolute;top:1690px;left:0;right:0;text-align:center;font:600 42px "DejaVu Sans",sans-serif;color:#e9d7a8}
</style>
<div class="brand">KERALA GOLD RATE</div>
<div class="ml">ഇന്നത്തെ<br>സ്വർണവില</div>
<div class="en">Kerala gold rate today</div>
<div class="coin"><div class="k">22K · 1 pavan</div><div class="p">__PAVAN__</div><div class="u">8 grams</div></div>
<div class="chip"><span>__CHIP__</span></div>
<div class="date">__DATE__ · keralagoldrates.in</div>"""


def build_cover(day):
    from playwright.sync_api import sync_playwright
    t, g, prev = rates()
    date = dt.date.fromisoformat(t["date"])
    diff = (g - prev) * 8 if prev else 0
    if diff > 0:
        chip, col = f"▲ ₹{inr(diff)} up from yesterday", "#7be0a0"
    elif diff < 0:
        chip, col = f"▼ ₹{inr(-diff)} down from yesterday", "#ff9a8a"
    else:
        chip, col = "No change from yesterday", "#e9d7a8"
    html = (COVER_HTML.replace("__PAVAN__", "₹" + inr(g * 8)).replace("__CHIP__", chip).replace("__CHIPC__", col)
            .replace("__DATE__", f"{date.day} {date.strftime('%b %Y')}"))
    fn = f"social/kerala-gold-rate-reel-cover-{day}.jpg"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.set_content(html)
        pg.wait_for_timeout(800)
        pg.screenshot(path=fn, type="jpeg", quality=92)
        b.close()
    log("cover", fn)
    return fn


STORY_HTML = """<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:"Manjari","Noto Sans Malayalam","Noto Sans","DejaVu Sans",sans-serif;color:#fbefcf;
background:linear-gradient(90deg,rgba(6,40,24,.55) 0%,rgba(6,40,24,.1) 70%),url(data:image/jpeg;base64,__BG__) center/cover no-repeat,#0b3a28}
.brand{position:absolute;top:250px;left:70px;display:flex;align-items:center;gap:20px;font:700 40px "DejaVu Sans",sans-serif;color:#ecce7d;letter-spacing:1px}
.brand img{width:84px;height:84px}
.ml{position:absolute;top:372px;left:70px;font-size:104px;font-weight:700;line-height:1.28;color:#f8e2a0;text-shadow:0 4px 28px rgba(0,0,0,.45)}
.en{position:absolute;top:660px;left:74px;font:600 40px "DejaVu Sans",sans-serif;color:#cfe0d6}
.date{position:absolute;top:735px;left:70px;padding:12px 32px;border-radius:50px;border:3px solid #d9a93f;background:rgba(6,40,24,.55);font:700 38px "DejaVu Sans",sans-serif;color:#f8e2a0}
.panel{position:absolute;top:880px;left:70px;right:70px;padding:44px 20px 40px;border-radius:44px;text-align:center;background:rgba(6,40,24,.74);border:3px solid rgba(236,206,125,.75);box-shadow:0 24px 80px rgba(0,0,0,.45)}
.lab{font:700 38px "DejaVu Sans",sans-serif;color:#ecce7d;letter-spacing:2px}
.big{font:800 176px/1.1 "DejaVu Sans",sans-serif;color:#fbefcf;letter-spacing:-3px;margin:8px 0 10px}
.chip{display:inline-block;padding:14px 38px;border-radius:50px;font:700 40px "DejaVu Sans",sans-serif;background:rgba(0,0,0,.35);border:3px solid __CHIPC__;color:__CHIPC__}
.rows{position:absolute;top:1405px;left:70px;right:70px;display:flex;gap:22px}
.rows div{flex:1;padding:26px 10px;border-radius:30px;text-align:center;background:rgba(6,40,24,.74);border:2px solid rgba(236,206,125,.6)}
.rows b{display:block;font:700 32px "DejaVu Sans",sans-serif;color:#cfe0d6}
.rows span{display:block;font:800 50px "DejaVu Sans",sans-serif;color:#f8e2a0;margin-top:6px}
.foot{position:absolute;top:1610px;left:190px;right:190px;padding:20px 0 18px;border-radius:60px;text-align:center;background:rgba(6,40,24,.82);border:2px solid rgba(236,206,125,.65)}
.foot b{display:block;font:700 46px "DejaVu Sans",sans-serif;color:#ecce7d}
.foot i{display:block;font:500 28px "DejaVu Sans",sans-serif;font-style:normal;color:#b9d0c3;margin-top:4px}
</style>
<div class="brand"><img src="data:image/png;base64,__COIN__">KERALA GOLD RATE</div>
<div class="ml">ഇന്നത്തെ<br>സ്വർണവില</div>
<div class="en">Kerala gold rate today</div>
<div class="date">__DATE__</div>
<div class="panel"><div class="lab">22K &middot; 1 PAVAN (8 g)</div><div class="big">__PAVAN__</div><div class="chip">__CHIP__</div></div>
<div class="rows"><div><b>22K / gram</b><span>__G22__</span></div><div><b>24K / gram</b><span>__G24__</span></div><div><b>18K / gram</b><span>__G18__</span></div></div>
<div class="foot"><b>keralagoldrates.in</b><i>Before making charges and GST</i></div>"""


def build_story(day):
    """1080x1920 Story picture on the green and gold artwork. Keeps the top 250 px and bottom 230 px free of key content (Instagram's own buttons sit there)."""
    from playwright.sync_api import sync_playwright
    t, g, prev = rates()
    date = dt.date.fromisoformat(t["date"])
    diff = (g - prev) * 8 if prev else 0
    if diff > 0:
        chip, col = f"\u25b2 \u20b9{inr(diff)} up from yesterday", "#7be0a0"
    elif diff < 0:
        chip, col = f"\u25bc \u20b9{inr(-diff)} down from yesterday", "#ff9a8a"
    else:
        chip, col = "No change from yesterday", "#e9d7a8"
    g18 = t.get("r18") or rc.gram(g, 18)
    b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
    html = (STORY_HTML.replace("__BG__", b64("hero-pattern.jpg")).replace("__COIN__", b64("icon-192.png"))
            .replace("__PAVAN__", "\u20b9" + inr(g * 8)).replace("__CHIP__", chip).replace("__CHIPC__", col)
            .replace("__DATE__", f"{date.day} {date.strftime('%b %Y')}")
            .replace("__G22__", "\u20b9" + inr(g)).replace("__G24__", "\u20b9" + inr(rc.gram(g, 24))).replace("__G18__", "\u20b9" + inr(g18)))
    fn = f"social/kerala-gold-rate-story-{day}.jpg"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.set_content(html)
        pg.wait_for_timeout(900)
        pg.screenshot(path=fn, type="jpeg", quality=92)
        b.close()
    log("story", fn)
    return fn


def build_reel(day):
    env = dict(os.environ)
    env["REEL_RATE"] = env.get("REEL_RATE") or "+10%"
    os.makedirs("reel-out", exist_ok=True)
    with open("reel-out/reel-log.txt", "w") as lf:
        subprocess.run([sys.executable, "make_reel.py"], env=env, stdout=lf, stderr=subprocess.STDOUT)
    name = "kerala-gold-rate-malayalam-male.mp4" if VARIANT == "male" else "kerala-gold-rate-malayalam.mp4"
    src = os.path.join("reel-out", name)
    if not os.path.exists(src):
        alt = os.path.join("reel-out", "kerala-gold-rate-malayalam.mp4")
        src = alt if os.path.exists(alt) else None
    if not src:
        log("no reel video was produced; see reel-out/reel-log.txt")
        return None
    dst = f"social/kerala-gold-rate-reel-{day}.mp4"
    subprocess.run(["cp", src, dst], check=True)
    log("reel", dst, os.path.getsize(dst))
    return dst


def reel_caption():
    t, g, prev = rates()
    date = dt.date.fromisoformat(t["date"])
    d = f"{date.day} {date.strftime('%b')}"
    diff = (g - prev) * 8 if prev else 0
    ml = f"{inr(abs(diff))} " + ("കൂടി" if diff > 0 else "കുറഞ്ഞു")
    en = ("up" if diff > 0 else "down") + f" ₹{inr(abs(diff))} from yesterday" if diff else "unchanged from yesterday"
    mlline = f"\nഇന്നലത്തേക്കാൾ ₹{ml}" if diff else ""
    return (f"ഇന്നത്തെ സ്വർണവില ({d}) 🥇\n\n22K: ₹{inr(g)} / ഗ്രാം\nപവൻ: ₹{inr(g * 8)}{mlline}\n\n"
            f"Kerala gold rate today ({d}): 22K ₹{inr(g)} per gram, ₹{inr(g * 8)} per pavan, {en}.\n\n"
            f"🔗 City rates, charts and calculator: {SITE}\n🔔 Follow for the rate every morning\n\n"
            "Before making charges and GST. Rates are indicative.\n\n"
            + HASHTAGS)


def alt_texts():
    t, g, prev = rates()
    d = t["date"]
    return {
        "today": f"Kerala gold rate today, {d}: 22K {inr(g)} rupees per gram, {inr(g * 8)} rupees per pavan",
        "pavan": f"Kerala 22K gold price for 1 to 10 pavan on {d}: 1 pavan {inr(g * 8)} rupees",
        "30days": f"Kerala 22K gold rate per pavan over the last 30 days, today {inr(g * 8)} rupees",
    }


# ------------------------------------------------------------------ git
def git(*a, check=True):
    return subprocess.run(["git", *a], check=check, capture_output=True, text=True)


def commit_push(msg, paths, remove=()):
    for r in remove:
        git("rm", "-q", "--ignore-unmatch", r, check=False)
    git("add", *paths, check=False)
    if not git("status", "--porcelain").stdout.strip():
        return
    git("commit", "-qm", msg)
    for i in range(5):
        git("pull", "-q", "--rebase", check=False)
        if git("push", "-q", check=False).returncode == 0:
            return
        time.sleep(5)
    raise SystemExit("could not push to GitHub")


def prune(today):
    out = []
    for f in os.listdir("social"):
        m = re.search(r"(\d{8})\.(jpg|mp4)$", f)
        if m and (dt.date.fromisoformat(f"{m.group(1)[:4]}-{m.group(1)[4:6]}-{m.group(1)[6:]}") < today - dt.timedelta(days=5)):
            if not f.startswith(("will-gold", "dubai-vs")):
                out.append("social/" + f)
    return out


# ------------------------------------------------------------------ hosting check
def wait_public(path, minutes=10):
    """Return a public URL that serves the file (a ?v= query avoids cached 404s)."""
    end = time.time() + minutes * 60
    i = 0
    while time.time() < end:
        i += 1
        url = f"{SITE}/{path}?v={int(time.time())}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kgr-bot"}), timeout=30) as r:
                if r.status == 200:
                    r.read(1024)
                    return url
        except Exception:
            pass
        time.sleep(15)
    raise SystemExit(f"{path} did not go live on the website within {minutes} minutes")


# ------------------------------------------------------------------ Instagram
def api(path, params=None, method="POST"):
    p = dict(params or {})
    p["access_token"] = TOKEN
    url = f"https://{HOST}/{VER}/{path}"
    if method == "GET":
        req = urllib.request.Request(url + "?" + urllib.parse.urlencode(p))
    else:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(p).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        body = body.replace(TOKEN, "***")
        raise SystemExit(f"Instagram API error {e.code} on {path}: {body[:600]}")


def wait_container(cid, minutes=10):
    end = time.time() + minutes * 60
    while time.time() < end:
        s = api(cid, {"fields": "status_code"}, "GET").get("status_code")
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Instagram could not process the media (status {s})")
        time.sleep(15)
    raise SystemExit("Instagram took too long to process the media")


def publish_reel(url, caption, cover_url=None):
    params = {"media_type": "REELS", "video_url": url, "caption": caption, "share_to_feed": "true"}
    if cover_url:
        params["cover_url"] = cover_url
    cid = api(f"{IGID}/media", params)["id"]
    wait_container(cid)
    return api(f"{IGID}/media_publish", {"creation_id": cid})["id"]


def publish_story(url):
    """A Story takes a picture only (no caption). It stays visible for 24 hours."""
    cid = api(f"{IGID}/media", {"media_type": "STORIES", "image_url": url})["id"]
    wait_container(cid)
    return api(f"{IGID}/media_publish", {"creation_id": cid})["id"]


def publish_carousel(urls, alts, caption):
    kids = []
    for key in ("today", "pavan", "30days"):
        p = {"image_url": urls[key], "is_carousel_item": "true"}
        if alts.get(key):
            p["alt_text"] = alts[key]
        kids.append(api(f"{IGID}/media", p)["id"])
    for k in kids:
        wait_container(k)
    cid = api(f"{IGID}/media", {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": caption})["id"]
    wait_container(cid)
    return api(f"{IGID}/media_publish", {"creation_id": cid})["id"]


def carousel_caption(first):
    note = "Swipe for the 1 to 10 pavan price list and the 30-day chart \u27a1\ufe0f"
    if "\n\nBefore making charges" in first:
        return first.replace("\n\nBefore making charges", "\n\n" + note + "\n\nBefore making charges", 1)
    return first + "\n\n" + note


def wait_until_publish_time():
    n = now_ist()
    t = n.replace(hour=PUBLISH_FROM[0], minute=PUBLISH_FROM[1], second=0, microsecond=0)
    if n < t:
        secs = (t - n).total_seconds()
        log(f"waiting {int(secs)} s until 10:00 India time")
        time.sleep(secs)


def main():
    args = sys.argv[1:]
    force = "--force" in args
    if "--token-test" in args:
        if not (TOKEN and IGID):
            raise SystemExit("IG_ACCESS_TOKEN / IG_USER_ID are not set")
        r = api(IGID, {"fields": "username"}, "GET")
        log("token works for account:", r.get("username"), "via", HOST)
        return
    if "--check" in args:
        go, why = gate(force)
        log("gate:", go, why)
        out = os.environ.get("GITHUB_OUTPUT")
        if out:
            open(out, "a").write(f"go={'true' if go else 'false'}\n")
        return
    dry = "--dry-run" in args
    host_only = "--host-only" in args
    go, why = gate(force, need_secrets=not (dry or host_only))
    if not go:
        log("not posting:", why)
        return
    today = now_ist().date()
    day = today.strftime("%Y%m%d")
    st = load_state()
    done = st.setdefault(today.isoformat(), {})

    caps = build_pictures(day) if WITH_CAROUSEL else {"today": reel_caption()}
    story = build_story(day)
    cover = build_cover(day) if WITH_REEL else None
    reel = build_reel(day) if WITH_REEL else None
    pics = [f"social/kerala-gold-rate-{n}-{day}.jpg" for n in ("today-royal", "pavan-list-royal", "30-days-royal")] if WITH_CAROUSEL else []
    files = [story] + pics + ([cover] if cover else []) + ([reel] if reel else [])
    if dry:
        log("dry run: built", files, "- nothing committed or published")
        return
    commit_push(f"Daily Instagram media for {today.isoformat()}", files, remove=prune(today))
    urls = {"story": wait_public(story)}
    log("live:", urls["story"])
    if WITH_CAROUSEL:
        for key, f in zip(["today", "pavan", "30days"], pics):
            urls[key] = wait_public(f)
            log("live:", urls[key])
    if cover:
        urls["cover"] = wait_public(cover)
    if reel:
        urls["reel"] = wait_public(reel)
    if host_only:
        log("HOSTED " + json.dumps({"urls": urls}, ensure_ascii=False))
        log("host only: media built and live, nothing published")
        return
    if not force:
        wait_until_publish_time()
    alts = alt_texts()
    failed = []
    for key in ITEMS:
        if key in done and not force:
            continue
        try:
            if key == "story":
                done[key] = publish_story(urls["story"])
            elif key == "carousel":
                done[key] = publish_carousel(urls, alts, carousel_caption(caps["today"]))
            else:
                if "reel" not in urls:
                    raise SystemExit("no reel video was built")
                done[key] = publish_reel(urls["reel"], reel_caption(), urls.get("cover"))
            log("published", key, done[key])
            save_state(st)
            commit_push(f"Record Instagram {key} {today.isoformat()}", [STATE])
        except SystemExit as e:
            log("FAILED", key, e)
            failed.append(key)
        time.sleep(20)
    if failed:
        raise SystemExit("not published: " + ", ".join(failed))
    log("Story" + (" and carousel" if WITH_CAROUSEL else "") + (" and Reel" if WITH_REEL else "") + " published")


if __name__ == "__main__":
    main()
