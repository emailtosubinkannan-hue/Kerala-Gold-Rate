#!/usr/bin/env python3
"""Make the daily gold-rate reel: animated video with a spoken line saying whether gold went up or down.

Renders reel.html frame by frame in a headless browser, speaks the text with the
free Microsoft neural voices (edge-tts), and joins them with ffmpeg.
If the voice cannot be made, the video is made without sound and a warning is printed.

  python make_reel.py            # writes reel-out/kerala-gold-rate-malayalam.mp4 and ...-malayalam-royal.mp4
  python make_reel.py --silent   # no voice at all (for testing)
"""
import asyncio
import base64
import functools
import http.server
import json
import os
import subprocess
import sys
import threading

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "reel-out")
FPS = 24
THEMES = [("classic", ""), ("royal", "-royal")]
# Sobhana is the only female Malayalam neural voice in this service (Midhun is male).
VOICE = os.environ.get("REEL_VOICE") or "ml-IN-SobhanaNeural"
RATE = os.environ.get("REEL_RATE") or "-8%"      # a little slower than default sounds calmer and clearer
PITCH = os.environ.get("REEL_PITCH") or "+0Hz"
MALE = os.environ.get("REEL_MALE_VOICE") or "ml-IN-MidhunNeural"
# one set of videos with the female voice, one with the male voice, so you can pick the one that sounds more natural
VOICES = {"ml": (VOICE, "malayalam"), "ml-male": (MALE, "malayalam-male")}


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def make_voice(text, voice, path, allow_backup=True, rate=None):
    """Return the name of the engine that made the voice, or None. Microsoft's neural voice first;
    if it is refused (cloud servers are sometimes blocked), Google's Malayalam voice as a backup."""
    try:
        import edge_tts

        async def go():
            await edge_tts.Communicate(text, voice, rate=rate or RATE, pitch=PITCH).save(path)

        # Playwright's sync API keeps an event loop running in this thread, and asyncio.run() refuses to start
        # inside it ("cannot be called from a running event loop"). A separate thread has no loop of its own.
        err = []

        def worker():
            try:
                asyncio.run(go())
            except Exception as ex:
                err.append(ex)

        t = threading.Thread(target=worker)
        t.start()
        t.join()
        if err:
            raise err[0]
        if os.path.getsize(path) > 2000:
            return "microsoft"
        print(f"WARNING: Microsoft voice gave an empty file ({voice})")
    except Exception as e:  # network blocked, service changed, package missing
        print(f"WARNING: Microsoft voice not made ({voice}): {type(e).__name__}: {e}")
    if not allow_backup:
        return None
    try:
        from gtts import gTTS
        gTTS(text=text, lang="ml").save(path)
        if os.path.getsize(path) > 2000:
            print("Using Google's Malayalam voice as the backup")
            return "google"
    except Exception as e:
        print(f"WARNING: backup voice not made: {type(e).__name__}: {e}")
    return None


def duration(path):
    """Exact length: decode the whole file (the length in a streamed mp3 header can be too short)."""
    r = subprocess.run(["ffmpeg", "-i", path, "-f", "null", "-"], capture_output=True, text=True)
    last = [l for l in r.stderr.replace("\r", "\n").split("\n") if "time=" in l][-1]
    h, m, s = last.split("time=")[1].split()[0].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def main():
    silent = "--silent" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    from playwright.sync_api import sync_playwright
    srv = serve()
    port = srv.server_address[1]
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 540, "height": 900})
        pg.goto(f"http://127.0.0.1:{port}/reel.html")
        pg.wait_for_function("window.reelReady===true", timeout=30000)
        pg.evaluate("document.fonts.ready")
        base_dur = pg.evaluate("window.reelDuration")
        for lang, (voice, name) in VOICES.items():
            text = pg.evaluate("l=>window.voiceText(l)", lang.split("-")[0])
            print(lang, "->", text)
            mp3 = os.path.join(OUT, f"voice-{lang}.mp3")
            male = lang.endswith("male")
            engine = None if silent else make_voice(text, voice, mp3, allow_backup=not male)
            have = bool(engine)
            if not silent and not have:
                # never publish a silent video as if it were finished
                print(f"::warning::No voice for {name}: video skipped")
                continue
            voice_len = duration(mp3) if have else 0
            total = max(base_dur, voice_len + 1.5)
            # stretch the animation so it finishes with the voice, never faster than normal
            speed = min(1.0, base_dur / max(1.0, total - 1.0))
            for theme, suffix in THEMES:
                pg.evaluate("t=>window.setTheme(t)", theme)
                n = int(total * FPS)
                out = os.path.join(OUT, f"kerala-gold-rate-{name}{suffix}.mp4")
                cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-"]
                cmd += ["-i", mp3] if have else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
                cmd += ["-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,apad", "-ar", "44100", "-movflags", "+faststart", out]
                ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                for i in range(n):
                    t = min(i / FPS * speed, base_dur)
                    data = pg.evaluate("t=>{window.renderFrame(t);return document.getElementById('cv').toDataURL('image/png')}", t)
                    ff.stdin.write(base64.b64decode(data.split(",", 1)[1]))
                ff.stdin.close()
                ff.wait()
                print(f"made {out} ({total:.1f}s, voice={'yes' if have else 'no'})")
        br.close()
    srv.shutdown()
    if not silent and not any(f.endswith(".mp4") for f in os.listdir(OUT)):
        print("::error::No video was made because no voice could be created")
        sys.exit(1)


if __name__ == "__main__":
    main()
