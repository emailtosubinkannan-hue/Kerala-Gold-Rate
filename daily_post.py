"""Daily Instagram post: three pictures and one Reel, published after the morning rate arrives.

    python daily_post.py --check            exit 0 and print go=true/false (is it time, is there a new rate, secrets set?)
    python daily_post.py                    build, host on the website, wait for 10:00 India time, publish
    python daily_post.py --dry-run          build only; nothing is committed or published
    python daily_post.py --force            ignore "already posted today"
    python daily_post.py --token-test       check that the Instagram token works (prints the account name only)

Secrets (GitHub): IG_ACCESS_TOKEN, IG_USER_ID.  Optional: IG_API_HOST (default graph.instagram.com),
IG_API_VERSION (default v23.0), REEL_VARIANT (female or male, default female).
"""
import base64, datetime as dt, io, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
SITE = "https://keralagoldrates.in"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
PUBLISH_FROM = (10, 0)            # India time: never publish before this
BUILD_FROM = (9, 50)              # India time: start building from here
STATE = "social/posted.json"
ITEMS = ["today", "pavan", "30days", "reel"]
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
            "#keralagoldrate #goldrate #goldratetoday #goldratekerala #pavan #916gold #gold #kerala #malayali #thrissur #kochi #kozhikode #malayalam")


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


def publish(kind, url, caption, alt=None):
    if kind == "reel":
        params = {"media_type": "REELS", "video_url": url, "caption": caption, "share_to_feed": "true"}
    else:
        params = {"image_url": url, "caption": caption}
        if alt:
            params["alt_text"] = alt
    cid = api(f"{IGID}/media", params)["id"]
    wait_container(cid)
    mid = api(f"{IGID}/media_publish", {"creation_id": cid})["id"]
    return mid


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
        r = api(IGID, {"fields": "username,account_type"}, "GET")
        log("token works for account:", r.get("username"), r.get("account_type"))
        return
    if "--check" in args:
        go, why = gate(force)
        log("gate:", go, why)
        out = os.environ.get("GITHUB_OUTPUT")
        if out:
            open(out, "a").write(f"go={'true' if go else 'false'}\n")
        return
    dry = "--dry-run" in args
    go, why = gate(force, need_secrets=not dry)
    if not go:
        log("not posting:", why)
        return
    today = now_ist().date()
    day = today.strftime("%Y%m%d")
    st = load_state()
    done = st.setdefault(today.isoformat(), {})

    caps = build_pictures(day)
    reel = build_reel(day)
    files = [f"social/kerala-gold-rate-{n}-{day}.jpg" for n in ("today-royal", "pavan-list-royal", "30-days-royal")] + ([reel] if reel else [])
    if dry:
        log("dry run: built", files, "- nothing committed or published")
        return
    commit_push(f"Daily Instagram media for {today.isoformat()}", files, remove=prune(today))
    urls = {}
    for key, f in zip(["today", "pavan", "30days"] + (["reel"] if reel else []), files):
        urls[key] = wait_public(f)
        log("live:", urls[key])
    if not force:
        wait_until_publish_time()
    alts = alt_texts()
    failed = []
    for key in ITEMS:
        if key in done and not force:
            continue
        if key not in urls:
            failed.append(key)
            continue
        try:
            done[key] = publish("reel" if key == "reel" else "image", urls[key],
                                reel_caption() if key == "reel" else caps[key], alts.get(key))
            log("published", key, done[key])
            save_state(st)
            commit_push(f"Record Instagram post {key} {today.isoformat()}", [STATE])
        except SystemExit as e:
            log("FAILED", key, e)
            failed.append(key)
        time.sleep(20)
    if failed:
        raise SystemExit("not published: " + ", ".join(failed))
    log("all four posts published")


if __name__ == "__main__":
    main()
