#!/usr/bin/env python3
"""Send the Gulf morning gold-rate push (about 10:00 local time) through OneSignal.

People pick their countries on /gulf-gold-rate-today.html. The page tags the device gulf_AE / gulf_SA / gulf_QA / gulf_KW /
gulf_OM / gulf_BH = 1 and glang = en or ml. This script sends one message per country to the devices tagged for it:
that country's 22K and 24K shop rate in local currency, and today's Kerala board rate converted to the same currency.

It sends for a country only when
  * local time there is 10:00 or later (UAE and Oman are UTC+4, Saudi Arabia, Qatar, Kuwait and Bahrain are UTC+3), and
  * it has not been sent there today (record: push-state-gulf.json), and
  * the Gulf shop rates in global.json are from today or yesterday, and today's Kerala rate is in data.json.
Run it a few times between 10:00 and 13:00 local time; GitHub starts scheduled runs late, so a later run still sends.

Needs secret ONESIGNAL_API_KEY and the App ID (onesignal.json). Options: --dry-run (print only), --force (ignore the sent record
and the clock), --country AE (only that country).
"""
import datetime as dt
import json
import subprocess
import sys

import send_push as sp

STATE = "push-state-gulf.json"
# code: (UTC offset hours, English name, Malayalam name, currency, peg per USD, decimals)
C = {
    "AE": (4, "UAE", "യുഎഇ", "AED", 3.6725, 2),
    "SA": (3, "Saudi Arabia", "സൗദി", "SAR", 3.75, 2),
    "QA": (3, "Qatar", "ഖത്തർ", "QAR", 3.64, 2),
    "KW": (3, "Kuwait", "കുവൈറ്റ്", "KWD", 0.307, 3),
    "OM": (4, "Oman", "ഒമാൻ", "OMR", 0.3845, 3),
    "BH": (3, "Bahrain", "ബഹ്റൈൻ", "BHD", 0.376, 3),
}
SLUG = "gulf-gold-rate-today.html"


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def messages(code, g22, g24, rate, usd):
    off, en, ml, cur, peg, dec = C[code]
    f = lambda v: f"{v:,.{dec}f}"
    k22 = rate / usd * peg
    gap = (rate - g22 * usd / peg) * 8          # rupees per pavan; positive = cheaper in the Gulf
    gap_en = f"{sp.inr(abs(gap))} per pavan {'cheaper' if gap >= 0 else 'costlier'} than Kerala"
    gap_ml = f"കേരളത്തേക്കാൾ പവന് {sp.inr(abs(gap))} {'കുറവ്' if gap >= 0 else 'കൂടുതൽ'}"
    en_t = f"{en} gold today: 22K {cur} {f(g22)}/g"
    en_b = f"24K {cur} {f(g24)}/g · Kerala 22K {sp.inr(rate)}/g = {cur} {f(k22)} · {gap_en}"
    ml_t = f"{ml} സ്വർണവില ഇന്ന്: 22K {cur} {f(g22)}/ഗ്രാം"
    ml_b = f"24K {cur} {f(g24)}/ഗ്രാം · കേരളം 22K {sp.inr(rate)}/ഗ്രാം = {cur} {f(k22)} · {gap_ml}"
    return {"en": (en_t, en_b), "ml": (ml_t, ml_b)}


def payload(app, code, lang, title, text):
    url = sp.SITE + ("/ml/" if lang == "ml" else "/") + SLUG + f"?utm_source=onesignal&utm_medium=push&utm_campaign=gulf-morning-{code.lower()}"
    return {
        "app_id": app, "target_channel": "push",
        "filters": [{"field": "tag", "key": f"gulf_{code}", "relation": "=", "value": "1"},
                    {"field": "tag", "key": "glang", "relation": "=", "value": lang}],
        "headings": {"en": title}, "contents": {"en": text}, "url": url,
        "chrome_web_icon": sp.SITE + "/icon-gulf-192.png", "chrome_web_badge": sp.SITE + "/icon-96.png", "firefox_icon": sp.SITE + "/icon-gulf-192.png",
        "web_push_topic": f"kgr-gulf-{code.lower()}", "ttl": 43200, "priority": 10,
    }


def commit_state():
    try:
        subprocess.run(["git", "add", STATE], check=True)
        if subprocess.run(["git", "diff", "--staged", "--quiet"]).returncode == 0:
            return
        subprocess.run(["git", "commit", "-q", "-m", "Gulf morning push sent"], check=True)
        subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"], check=True)
        subprocess.run(["git", "push", "-q"], check=True)
    except Exception as e:
        print("could not save", STATE, e)


def main():
    a = sys.argv[1:]
    force, dry = "--force" in a, "--dry-run" in a
    only = a[a.index("--country") + 1].upper() if "--country" in a else None
    app = sp.app_id()
    if not (sp.KEY and app) and not dry:
        print("OneSignal is not set up yet (needs the App ID and the ONESIGNAL_API_KEY secret). Nothing sent.")
        return
    g = load("global.json", {})
    gulf = g.get("gulf") or {}
    r = gulf.get("r") or {}
    fx = g.get("usdinr") or {}
    if not r or not fx:
        print("no Gulf rates yet. Nothing sent.")
        return
    usd = float(fx[sorted(fx)[-1]])
    d = load("data.json", {})
    rate = (d.get("today") or {}).get("m") or 0
    if not rate:
        print("no Kerala rate yet. Nothing sent.")
        return
    gdate = gulf.get("date", "")
    st = load(STATE, {})
    utc = dt.datetime.now(dt.timezone.utc)
    changed = False
    for code, (off, *_rest) in C.items():
        if only and code != only:
            continue
        local = utc + dt.timedelta(hours=off)
        today = local.date().isoformat()
        if not force:
            if local.hour < 10 or local.hour >= 13:
                print(code, "outside the 10:00-13:00 local window. Skipped.")
                continue
            if (st.get(code) or {}).get("date") == today:
                print(code, "already sent today.")
                continue
            if gdate < (local.date() - dt.timedelta(days=1)).isoformat():
                print(code, f"Gulf rates are from {gdate}, too old. Skipped.")
                continue
        p = r.get(code) or {}
        g24 = p.get("24") or (p.get("22") or 0) * 24 / 22
        g22 = p.get("22") or g24 * 22 / 24
        if not g22:
            print(code, "no rate. Skipped.")
            continue
        msgs = messages(code, g22, g24, rate, usd)
        for lang in ("en", "ml"):
            print(code, lang, "|", msgs[lang][0], "|", msgs[lang][1])
        if dry:
            continue
        sent = {}
        for lang in ("en", "ml"):
            res = sp.post(payload(app, code, lang, *msgs[lang]))
            sent[lang] = {"id": res.get("id"), "recipients": res.get("recipients")}
            print(code, lang, "sent:", sent[lang], ("errors: " + json.dumps(res["errors"])[:200]) if res.get("errors") else "")
        if not force:
            st[code] = {"date": today, "sent_at": local.isoformat(timespec="minutes"), "sent": sent}
            changed = True
    if changed:
        json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        commit_state()


if __name__ == "__main__":
    main()
