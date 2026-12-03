#!/usr/bin/env python3
"""Send the morning gold-rate push notification through OneSignal.

Runs at the end of the rate workflow (every 10 minutes in the morning). It sends nothing unless:
  * today's board (morning) rate is in data.json, and
  * it has not been sent yet today (record: push-state.json).
If the board corrects the morning rate later the same day, one short "rate corrected" message goes out
(at most two corrections a day). Afternoon and evening changes never trigger a message.

Needs: secret ONESIGNAL_API_KEY (the app's REST API key) and the App ID (onesignal.json, or ONESIGNAL_APP_ID).
Options: --test  send only to devices tagged test=1 (open the site once with ?pushtest=1 on your phone)
         --force send again even if today was already sent
         --dry-run  print the messages and send nothing
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

SITE = "https://keralagoldrates.in"
STATE = "push-state.json"
API = "https://api.onesignal.com/notifications?c=push"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
KEY = os.environ.get("ONESIGNAL_API_KEY", "").strip()


def now_ist():
    return dt.datetime.now(IST)


def inr(n):
    s = str(int(round(n)))
    if len(s) <= 3:
        return "₹" + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return "₹" + ",".join(parts + [tail])


def last_slot(o):
    return (o.get("e") or o.get("a") or o.get("m") or 0) if o else 0


def app_id():
    a = os.environ.get("ONESIGNAL_APP_ID", "").strip()
    if a:
        return a
    try:
        return json.load(open("onesignal.json", encoding="utf-8")).get("appId", "")
    except Exception:
        return ""


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def save_state(st):
    json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def today_rate():
    d = json.load(open("data.json", encoding="utf-8"))
    t = d.get("today") or {}
    sl = d.get("slots") or {}
    prev = 0
    for k in sorted(sl, reverse=True):
        if k < (t.get("date") or ""):
            prev = last_slot(sl[k])
            break
    return t, prev


def messages(rate, prev, fixed):
    """(english title, english body, malayalam title, malayalam body)"""
    diff = rate - prev if prev else 0
    pav = inr(rate * 8)
    if prev:
        en_d = f" · up {inr(diff)} since yesterday" if diff > 0 else f" · down {inr(-diff)} since yesterday" if diff < 0 else " · no change since yesterday"
        ml_d = f" · ഇന്നലത്തേക്കാൾ {inr(diff)} കൂടി" if diff > 0 else f" · ഇന്നലത്തേക്കാൾ {inr(-diff)} കുറഞ്ഞു" if diff < 0 else " · ഇന്നലെ മുതൽ മാറ്റമില്ല"
    else:
        en_d = ml_d = ""
    if fixed:
        et = f"Kerala gold rate corrected: {inr(rate)}/g"
        mt = f"സ്വർണവില തിരുത്തി: {inr(rate)}/ഗ്രാം"
    else:
        et = f"Kerala gold rate today: {inr(rate)}/g"
        mt = f"ഇന്നത്തെ സ്വർണവില: {inr(rate)}/ഗ്രാം"
    return et, f"22K · {pav} per pavan{en_d}", mt, f"22K · പവന് {pav}{ml_d}"


def post(body):
    last = ""
    for scheme in ("Key", "Basic"):
        req = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST", headers={
            "Content-Type": "application/json", "Accept": "application/json",
            "Authorization": f"{scheme} {KEY}"})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            last = e.read().decode("utf-8", "replace")[:400].replace(KEY, "***")
            if e.code in (401, 403) and scheme == "Key":
                continue
            raise SystemExit(f"OneSignal refused the message (HTTP {e.code}): {last}")
        except Exception as e:
            raise SystemExit(f"OneSignal could not be reached: {str(e).replace(KEY, '***')}")
    raise SystemExit(f"OneSignal refused the key: {last}")


def payload(app, lang, title, text, test):
    if test:
        flt = [{"field": "tag", "key": "test", "relation": "=", "value": "1"}]
        if lang == "ml":
            return None   # a test goes out once, in English
    elif lang == "ml":
        flt = [{"field": "tag", "key": "lang", "relation": "=", "value": "ml"}]
    else:
        flt = [{"field": "tag", "key": "lang", "relation": "=", "value": "en"},
               {"operator": "OR"}, {"field": "tag", "key": "lang", "relation": "not_exists"}]
    url = SITE + ("/ml/" if lang == "ml" else "/") + "?utm_source=onesignal&utm_medium=push&utm_campaign=morning-rate"
    return {
        "app_id": app, "target_channel": "push", "filters": flt,
        "headings": {"en": title}, "contents": {"en": text},
        "url": url, "chrome_web_icon": SITE + "/icon-192.png", "chrome_web_badge": SITE + "/icon-96.png",
        "firefox_icon": SITE + "/icon-192.png", "web_push_topic": "kgr-morning-rate",
        "ttl": 43200, "priority": 10,
    }


def wait_live(rate, tries=24):
    """Wait until the public site shows the new rate (the site is rebuilt a minute or two after the commit)."""
    for i in range(tries):
        try:
            u = f"{SITE}/data.json?v={int(time.time())}"
            with urllib.request.urlopen(urllib.request.Request(u, headers={"Cache-Control": "no-cache"}), timeout=20) as r:
                if (json.load(r).get("today") or {}).get("m") == rate:
                    print("the site shows the new rate")
                    return True
        except Exception:
            pass
        time.sleep(20)
    print("the site did not show the new rate in time; sending anyway")
    return False


def commit_state():
    try:
        subprocess.run(["git", "add", STATE], check=True)
        if subprocess.run(["git", "diff", "--staged", "--quiet"]).returncode == 0:
            return
        subprocess.run(["git", "commit", "-q", "-m", "Morning push sent"], check=True)
        subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"], check=True)
        subprocess.run(["git", "push", "-q"], check=True)
    except Exception as e:
        print("could not save push-state.json:", e)


def main():
    a = sys.argv[1:]
    test, force, dry = "--test" in a, "--force" in a, "--dry-run" in a
    app = app_id()
    if not (KEY and app) and not dry:
        print("OneSignal is not set up yet (needs the App ID and the ONESIGNAL_API_KEY secret). Nothing sent.")
        return
    n = now_ist()
    today = n.date().isoformat()
    t, prev = today_rate()
    rate = t.get("m") or 0
    if t.get("date") != today or not rate:
        print(f"the morning rate for {today} is not in yet. Nothing sent.")
        return
    st = load_state()
    fixed = False
    if not test and not force:
        if st.get("date") == today:
            if st.get("rate") == rate:
                print("today's push was already sent.")
                return
            if st.get("fixes", 0) >= 2 or n.hour >= 14:
                print("rate changed after the push, but no more corrections are sent today.")
                return
            fixed = True
    msgs = messages(rate, prev, fixed)
    print("English :", msgs[0], "|", msgs[1])
    print("Malayalam:", msgs[2], "|", msgs[3])
    if dry:
        return
    if not test:
        wait_live(rate)
    sent = {}
    for lang, title, text in (("en", msgs[0], msgs[1]), ("ml", msgs[2], msgs[3])):
        body = payload(app, lang, ("[TEST] " if test else "") + title, text, test)
        if not body:
            continue
        r = post(body)
        sent[lang] = {"id": r.get("id"), "recipients": r.get("recipients")}
        print(lang, "sent:", sent[lang], ("errors: " + json.dumps(r["errors"])[:200]) if r.get("errors") else "")
    if test:
        return
    st = {"date": today, "rate": rate, "fixes": (st.get("fixes", 0) + 1) if fixed else 0,
          "sent_at": n.isoformat(timespec="minutes"), "sent": sent}
    save_state(st)
    commit_state()


if __name__ == "__main__":
    main()
