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


def make_voice(text, voice, path):
    try:
        import edge_tts

        async def go():
            await edge_tts.Communicate(text, voice, rate=RATE, pitch=PITCH).save(path)

        asyncio.run(go())
        return os.path.getsize(path) > 2000
    except Exception as e:  # network blocked, service changed, package missing
        print(f"WARNING: voice not made ({voice}): {e}")
        return False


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
            have = (not silent) and make_voice(text, voice, mp3)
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
                        "-c:a", "aac", "-b:a", "160k", "-af", "apad", "-movflags", "+faststart", out]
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


if __name__ == "__main__":
    main()
