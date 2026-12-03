#!/usr/bin/env python3
"""Make the two Malayalam explainer videos (9:16, voice-over, subtitles) for Instagram.

  1. "Will gold fall further?"   (this month's chart, why prices move, India's import duty)
  2. "Is gold cheaper in Dubai?" (today's Dubai vs Kerala price from global.json, duty, VAT, carry limits)

Each scene is spoken by the voice (male Microsoft Malayalam voice first, Google's Malayalam voice as the backup),
and the scene lasts as long as its sentence, so the picture and the voice stay together.

  python make_explainer.py            # writes reel-out/explainer-*.mp4 and reel-out/explainer-log.txt
  python make_explainer.py --silent   # no voice (for checking the pictures)
"""
import base64
import json
import os
import subprocess
import sys

import make_reel as mr
import pages_gen as pg

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "reel-out")
FPS = 24
VOICE = os.environ.get("EXPLAINER_VOICE") or "ml-IN-MidhunNeural"
RATE = os.environ.get("EXPLAINER_RATE") or "+25%"   # brisk: viewers leave slow videos
GOLD, RED, GREEN, ORANGE = "#d9a93a", "#ef6a5b", "#69d391", "#e8a05a"

THOUSANDS = {1: "ആയിരം", 2: "രണ്ടായിരം", 3: "മൂവായിരം", 4: "നാലായിരം", 5: "അയ്യായിരം", 6: "ആറായിരം", 7: "ഏഴായിരം",
             8: "എണ്ണായിരം", 9: "ഒമ്പതിനായിരം", 10: "പതിനായിരം", 11: "പതിനൊന്നായിരം", 12: "പന്ത്രണ്ടായിരം",
             13: "പതിമൂവായിരം", 14: "പതിനാലായിരം", 15: "പതിനയ്യായിരം", 16: "പതിനാറായിരം", 17: "പതിനേഴായിരം",
             18: "പതിനെണ്ണായിരം", 19: "പത്തൊമ്പതിനായിരം", 20: "ഇരുപതിനായിരം"}


def rupees_words(n):
    """Spoken amount, rounded to the nearest thousand, so the voice never reads a long digit string."""
    n = abs(n)
    if n < 500:
        return "ആയിരം രൂപയിൽ താഴെ"
    k = int(round(n / 1000.0))
    k = max(k, 1)
    if k in THOUSANDS:
        return "ഏകദേശം " + THOUSANDS[k] + " രൂപ"
    return "ഗണ്യമായ തുക"


def load():
    d = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    g = json.load(open(os.path.join(ROOT, "global.json"), encoding="utf-8"))
    days = sorted(d["days"].items())
    return d, g, days


def dubai_facts(rate, g):
    gulf = (g.get("gulf") or {})
    ae = (gulf.get("r") or {}).get("AE") or {}
    fx = g.get("usdinr") or {}
    if not ae or not fx:
        return None
    usd = float(fx[sorted(fx)[-1]])
    loc = ae.get("22") or (ae.get("24") or 0) * 22 / 24
    if not loc:
        return None
    dub_g = loc * usd / 3.6725
    return {"dub_g": dub_g, "diff_pavan": (rate - dub_g) * 8, "pct": (rate - dub_g) / rate * 100, "usd": usd, "aed": loc}


def short(date):
    y, m, dd = date.split("-")
    return f"{int(dd)} {pg.MONTHS['en'][int(m) - 1]}" if hasattr(pg, "MONTHS") else date


def spec_one(days):
    last = days[-30:]
    series = [v * 8 for _, v in last]
    hi = max(series)
    today = series[-1]
    hi_i = series.index(hi)
    drop = hi - today
    scenes = []
    scenes.append(dict(kind="question", head="ഇനിയും സ്വർണവില താഴുമോ?", chip=f"ഇന്ന് ₹{pg.inr(today)} / പവൻ",
                       cap="ഇനിയും സ്വർണവില താഴുമോ?"))
    if drop >= 1000:
        cap2 = f"ഈ മാസത്തെ ഉയർന്ന വിലയിൽ നിന്ന് പവന് {rupees_words(drop)} കുറഞ്ഞു."
    else:
        cap2 = "ഈ മാസത്തെ ഉയർന്ന വിലയോട് അടുത്താണ് ഇന്നത്തെ വില."
    scenes.append(dict(kind="chart", head="കഴിഞ്ഞ 30 ദിവസം", series=series, hiLabel=f"ഉയർന്നത് ₹{pg.inr(hi)}",
                       todayLabel=f"ഇന്ന് ₹{pg.inr(today)}", frm=short(last[0][0]), to=short(last[-1][0]), cap=cap2))
    scenes.append(dict(kind="cards", head="ഡോളറും പലിശനിരക്കും",
                       items=[dict(ic="usd", t="ഡോളർ ശക്തമാകുന്നു"), dict(ic="pct", t="അമേരിക്കയിൽ പലിശനിരക്ക് ഉയരുന്നു"),
                              dict(ic="down", t="സ്വർണവില താഴാം", col=RED)],
                       cap="ഡോളറും പലിശനിരക്കും ഉയരുമ്പോൾ സ്വർണവില താഴാം."))
    scenes.append(dict(kind="cards", head="ലാഭമെടുപ്പ്",
                       items=[dict(ic="coin", t="വില ഉയരുമ്പോൾ നിക്ഷേപകർ വിൽക്കുന്നു"), dict(ic="down", t="വിൽപ്പന കൂടി വില താഴുന്നു", col=RED)],
                       cap="ലാഭം എടുക്കാൻ നിക്ഷേപകർ വിൽക്കുമ്പോഴും വില താഴാം."))
    scenes.append(dict(kind="cards", head="കേന്ദ്ര ബാങ്കുകൾ",
                       items=[dict(ic="bank", t="കേന്ദ്ര ബാങ്കുകൾ സ്വർണം വാങ്ങുന്നു"), dict(ic="up", t="വിലയ്ക്ക് പിന്തുണ കിട്ടുന്നു", col=GREEN)],
                       cap="പക്ഷേ കേന്ദ്ര ബാങ്കുകൾ വാങ്ങുന്നത് വിലയ്ക്ക് പിന്തുണ നൽകും."))
    scenes.append(dict(kind="stack", head="ഇന്ത്യയിലെ നികുതി",
                       parts=[dict(l="സ്വർണത്തിന്റെ വില", v=100, col=GOLD), dict(l="ഇറക്കുമതി നികുതി 15%", v=15, col=RED),
                              dict(l="ജി.എസ്.ടി 3% (ബില്ലിൽ)", v=3.45, col=ORANGE)], total="≈ 118",
                       cap="ഇന്ത്യയിൽ ഇറക്കുമതി നികുതി പതിനഞ്ച് ശതമാനമാണ്. അതുകൊണ്ടാണ് ഇവിടെ വില കൂടുതൽ."))
    scenes.append(dict(kind="cards", head="ഉറപ്പ് പറയാനാവില്ല",
                       items=[dict(ic="q", t="നാളെ വില ഉയരുമോ താഴുമോ എന്ന് ആർക്കും ഉറപ്പില്ല"), dict(ic="calc", t="വാങ്ങും മുൻപ് അന്നത്തെ വില നോക്കുക"),
                              dict(ic="rupee", t="പണിക്കൂലിയും ജി.എസ്.ടിയും ചേർത്ത ബിൽ താരതമ്യം ചെയ്യുക")],
                       cap="ഇനി എന്ത് സംഭവിക്കുമെന്ന് ആർക്കും ഉറപ്പില്ല. വാങ്ങും മുൻപ് അന്നത്തെ വില നോക്കുക."))
    scenes.append(dict(kind="end", head="ശ്രദ്ധിക്കുക", line="ഇത് സാമ്പത്തിക ഉപദേശമല്ല", cap="ഇത് സാമ്പത്തിക ഉപദേശമല്ല. ദിവസവും വില അറിയാൻ കേരള ഗോൾഡ് റേറ്റ്സ് ഡോട്ട് ഇൻ."))
    return scenes


def spec_two(days, f):
    rate = days[-1][1]
    pav = rate * 8
    dpav = f["dub_g"] * 8
    cheaper = f["diff_pavan"] >= 0
    word = "കുറവ്" if cheaper else "കൂടുതൽ"
    scenes = []
    scenes.append(dict(kind="question", head="ദുബായിൽ സ്വർണം വിലക്കുറവാണോ?", chip=f"22K പവൻ: കേരളം ₹{pg.inr(pav)}",
                       cap="ദുബായിൽ സ്വർണം ശരിക്കും വിലക്കുറവാണോ?"))
    scenes.append(dict(kind="compare", head="ഇന്നത്തെ വില", a=dict(l="കേരളം", v=pav, txt=f"₹{pg.inr(pav)}", col=GOLD),
                       b=dict(l="ദുബായ്", v=dpav, txt=f"₹{pg.inr(dpav)}", col=GREEN),
                       badge=f"പവന് ₹{pg.inr(abs(f['diff_pavan']))} {word}", badgeCol=GREEN if cheaper else RED,
                       cap=f"ഇന്ന് ഒരു പവന് ദുബായിൽ കേരളത്തേക്കാൾ {rupees_words(f['diff_pavan'])} {word} ആണ്."))
    scenes.append(dict(kind="stack", head="എന്തുകൊണ്ട്?",
                       parts=[dict(l="ലോകവില", v=100, col=GOLD), dict(l="ഇന്ത്യയിലെ ഇറക്കുമതി നികുതി 15%", v=15, col=RED),
                              dict(l="ജി.എസ്.ടി 3% (ബില്ലിൽ)", v=3.45, col=ORANGE)], total="≈ 118",
                       cap="കാരണം ഇന്ത്യയിലെ ഇറക്കുമതി നികുതി പതിനഞ്ച് ശതമാനമാണ്."))
    scenes.append(dict(kind="cards", head="ദുബായിലും നികുതിയുണ്ട്",
                       items=[dict(ic="pct", t="സ്വർണാഭരണത്തിന് 5% വാറ്റ്"), dict(ic="plane", t="സന്ദർശകർക്ക് പലപ്പോഴും തിരികെ കിട്ടും", col=GREEN)],
                       cap="ദുബായിൽ അഞ്ച് ശതമാനം വാറ്റുണ്ട്. സന്ദർശകർക്ക് പലപ്പോഴും തിരികെ കിട്ടും."))
    scenes.append(dict(kind="limit", head="നികുതിയില്ലാതെ കൊണ്ടുവരാം",
                       a=dict(big="40 g", l="സ്ത്രീകൾ"), b=dict(big="20 g", l="മറ്റുള്ളവർ"),
                       note="ഒരു വർഷത്തിലധികം വിദേശത്ത് താമസിച്ച ഇന്ത്യൻ വംശജർക്ക്, ആഭരണം മാത്രം",
                       cap="നികുതിയില്ലാതെ സ്ത്രീകൾക്ക് നാൽപ്പത് ഗ്രാമും മറ്റുള്ളവർക്ക് ഇരുപത് ഗ്രാമും കൊണ്ടുവരാം."))
    scenes.append(dict(kind="cards", head="ബില്ല് താരതമ്യം ചെയ്യുക",
                       items=[dict(ic="plane", t="പരിധിക്ക് മുകളിൽ ഇന്ത്യയിൽ നികുതി നൽകണം", col=RED), dict(ic="calc", t="പണിക്കൂലി ഉൾപ്പെടെ അവസാന ബിൽ നോക്കുക"),
                              dict(ic="rupee", t="നാട്ടിലെ വിലയുമായി താരതമ്യം ചെയ്യുക")],
                       cap="പരിധിക്ക് മുകളിൽ നികുതി നൽകണം. അതുകൊണ്ട് പണിക്കൂലി ഉൾപ്പെടെ അവസാന ബിൽ താരതമ്യം ചെയ്യുക."))
    scenes.append(dict(kind="end", head="ശ്രദ്ധിക്കുക", line="ഇവ ഏകദേശ വിലകളാണ്, നിയമങ്ങൾ മാറാം",
                       cap="ഇവ ഏകദേശ വിലകളാണ്. ദിവസവും വില അറിയാൻ കേരള ഗോൾഡ് റേറ്റ്സ് ഡോട്ട് ഇൻ."))
    return scenes


MIN_DUR = {"question": 2.2, "chart": 3.4, "stack": 3.6, "compare": 3.4, "limit": 3.4, "flow": 3.2, "end": 2.8}


def scene_audio(i, sc, tag, silent, log):
    """Returns (path or None, seconds). The voice for one scene."""
    if silent:
        return None, max(2.0, len(sc["cap"]) / 16.0)
    mp3 = os.path.join(OUT, f"{tag}-{i}.mp3")
    eng = mr.make_voice(sc["cap"], VOICE, mp3, allow_backup=True, rate=RATE)
    if not eng:
        return None, 0
    log.append(eng)
    return mp3, mr.duration(mp3)


def make_video(name, scenes, pw_page, silent, log):
    tag = name.replace(".mp4", "")
    for i, sc in enumerate(scenes):
        path, sec = scene_audio(i, sc, tag, silent, log)
        if not silent and not path:
            print(f"::error::No voice for {name} scene {i}")
            return False
        sc["_mp3"] = path
        sc["dur"] = round(max(MIN_DUR.get(sc["kind"], 3.4), sec + 0.35), 2)
        if sc["kind"] == "cards":
            sc["dur"] = max(sc["dur"], 1.0 + 0.6 * len(sc["items"]) + 0.6)
        sc["frm"] = sc.get("frm")
        sc["from"], sc["to"] = sc.pop("frm", None), sc.get("to")
    # audio track: each scene's sentence starts a little after the picture does, padded to the scene length
    wavs = []
    for i, sc in enumerate(scenes):
        w = os.path.join(OUT, f"{tag}-{i}.wav")
        if sc["_mp3"]:
            af = f"adelay=150|150,apad=whole_dur={sc['dur']}"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sc["_mp3"], "-af", af, "-t", str(sc["dur"]), "-ar", "44100", "-ac", "2", w], check=True)
        else:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(sc["dur"]), w], check=True)
        wavs.append(w)
    lst = os.path.join(OUT, f"{tag}-list.txt")
    open(lst, "w").write("".join(f"file '{w}'\n" for w in wavs))
    allwav = os.path.join(OUT, f"{tag}-all.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", allwav], check=True)
    clean = [{k: v for k, v in sc.items() if not k.startswith("_")} for sc in scenes]
    pw_page.evaluate("s=>window.setSpec(s)", {"scenes": clean})
    out = os.path.join(OUT, name)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", allwav,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = 0
    for i, sc in enumerate(clean):
        n = int(sc["dur"] * FPS)
        for k in range(n):
            data = pw_page.evaluate("a=>window.renderScene(a[0],a[1])", [i, k / FPS])
            ff.stdin.write(base64.b64decode(data.split(",", 1)[1]))
        total += sc["dur"]
    ff.stdin.close()
    ff.wait()
    print(f"made {out} ({total:.1f}s, {len(clean)} scenes, voice={'no' if silent else 'yes'})")
    json.dump(clean, open(os.path.join(OUT, f"{tag}-spec.json"), "w"), ensure_ascii=False, indent=1)
    return True


def main():
    silent = "--silent" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    d, g, days = load()
    f = dubai_facts(days[-1][1], g)
    from playwright.sync_api import sync_playwright
    srv = mr.serve()
    port = srv.server_address[1]
    log = []
    made = 0
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": 360, "height": 640})
        page.goto(f"http://127.0.0.1:{port}/explainer.html")
        page.wait_for_function("window.explainerReady===true", timeout=30000)
        page.evaluate("document.fonts.ready")
        jobs = [("explainer-1-will-gold-fall.mp4", spec_one(days))]
        if f:
            jobs.append(("explainer-2-dubai-vs-kerala.mp4", spec_two(days, f)))
        else:
            print("::warning::No Dubai price in global.json, video 2 skipped")
        for name, scenes in jobs:
            if make_video(name, scenes, page, silent, log):
                made += 1
        br.close()
    srv.shutdown()
    print("voice engines used:", sorted(set(log)) or ("none (silent)" if silent else "none"))
    if not made:
        print("::error::No explainer video was made")
        sys.exit(1)


if __name__ == "__main__":
    main()
