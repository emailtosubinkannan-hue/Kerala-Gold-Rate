#!/usr/bin/env python3
"""Fetch today's Kerala 22K gold rate (per gram) and store it in data.json.

Runs on a schedule in GitHub Actions. If no source can be read, or the value
looks wrong, the script exits with an error and leaves data.json untouched.
"""
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
DATA_FILE = "data.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; KeralaGoldRateBot/1.0)"}


def strip_tags(html):
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text)


def num(s):
    return int(s.replace(",", ""))


def parse_keralagold_org(html):
    # 1) structured data block on the page
    m = re.search(r"Gold Rate in Kerala[^}]*?\"price\"\s*:\s*(\d{4,6})", html, re.S)
    if m:
        return int(m.group(1))
    # 2) visible text
    text = strip_tags(html)
    for pat in (r"22K Gold / 1 Gram\s*₹\s*([\d,]+)", r"22K / Gram\s*₹\s*([\d,]+)"):
        m = re.search(pat, text)
        if m:
            return num(m.group(1))
    return None


def parse_keralagoldrates_com(html):
    text = strip_tags(html)
    m = re.search(r"₹\s*([\d,]+)\s*/\s*gram", text)
    return num(m.group(1)) if m else None


AKGSMA_URL = "https://akgsma.com/"


def parse_akgsma(html):
    """The official board rate page: 'Today's Rate (DD/MM/YYYY)', '22K916 (1gm) - ₹ 11720', '18K750 ...'.
    Returns {"date": "YYYY-MM-DD", "r22": int, "r18": int or None}, or None when the page has no 22K rate."""
    text = strip_tags(html)
    d = re.search(r"Today.?s\s+Rate\s*\(\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*\)", text)
    m22 = re.search(r"22K\s*916[^₹\d]*(?:\(1\s*gm\))?[^₹]*₹\s*([\d,]+)", text)
    if not (d and m22):
        return None
    m18 = re.search(r"18K\s*750[^₹]*₹\s*([\d,]+)", text)
    # "Silver (1gm) - ₹ 165" (the line "925 Hall Marked Silver (1gm) - ₹ NA" is skipped when it has no number)
    ms = re.search(r"(?<!Marked )Silver\s*\(1\s*gm\)[^₹\d]*₹\s*([\d,]+)", text)
    return {"date": "%04d-%02d-%02d" % (int(d.group(3)), int(d.group(2)), int(d.group(1))),
            "r22": num(m22.group(1)), "r18": num(m18.group(1)) if m18 else None,
            "silver": num(ms.group(1)) if ms else None}


def fetch_akgsma(previous):
    """Read akgsma.com. Returns the parsed rate, or None if it cannot be read or looks wrong."""
    for attempt in range(4):
        try:
            req = urllib.request.Request(AKGSMA_URL, headers=UA)
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
            off = parse_akgsma(html)
        except Exception as exc:
            print(f"{AKGSMA_URL}: failed ({exc})")
            off = None
        if off:
            r = off["r22"]
            if not (3000 <= r <= 100000) or (previous and abs(r - previous) / previous > 0.15):
                print(f"{AKGSMA_URL}: rate {r} looks wrong, ignored")
                return None
            print(f"{AKGSMA_URL}: dated {off['date']}, 22K = {r}/g, 18K = {off['r18']}/g, silver = {off['silver']}/g")
            return off
        if attempt < 3:
            time.sleep(15 * (attempt + 1))  # the runner's network can drop for a moment
    return None


SOURCES = [
    ("https://keralagold.org/", parse_keralagold_org),
    ("https://keralagoldrates.com/", parse_keralagoldrates_com),
]


def fetch_rate(previous):
    for url, parser in SOURCES:
        try:
            req = urllib.request.Request(url, headers=UA)
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
            rate = parser(html)
        except Exception as exc:  # network or parse problem: try next source
            print(f"{url}: failed ({exc})")
            continue
        if rate is None:
            print(f"{url}: could not find the rate on the page")
            continue
        if not (3000 <= rate <= 100000):
            print(f"{url}: rate {rate} is outside the sane range, ignored")
            continue
        if previous and abs(rate - previous) / previous > 0.15:
            print(f"{url}: rate {rate} jumped more than 15% from {previous}, ignored")
            continue
        print(f"{url}: 22K = {rate}/g")
        return rate
    return None


def main():
    with open(DATA_FILE, encoding="utf-8") as f:
        data = json.load(f)

    days = data["days"]
    previous = days[max(days)] if days else None
    now = datetime.now(IST)
    today = now.strftime("%Y-%m-%d")
    rate, verified, r18, silver = None, False, None, None
    off = fetch_akgsma(previous)
    if off and off["date"] == today:
        rate, verified, r18 = off["r22"], True, off["r18"]  # the AKGSMA board rate for today
        silver = off.get("silver")
    elif off:
        print(f"akgsma.com still shows the rate of {off['date']}, not {today}; using the other sources")
    for attempt in range(3 if rate is None else 0):  # the rate sites can lag or time out: try a few times
        rate = fetch_rate(previous)
        if rate is not None:
            break
        if attempt < 2:
            print("Retrying in 30 seconds...")
            time.sleep(30)
    if rate is None:
        print("No valid rate found. data.json left unchanged.")
        sys.exit(1)

    # akgsma.com could not be reached this time, but another source shows the very rate that was already
    # read from akgsma.com today: it is still the verified board rate, so keep the tick.
    t0 = data["today"]
    if not verified and t0.get("date") == today and t0.get("v") and days.get(today) == rate:
        verified, r18 = True, t0.get("r18")
        print("akgsma.com unreachable, but the rate matches today's verified AKGSMA rate: staying verified")

    # AKGSMA silver rate per gram, kept as its own history. Only the board's own figure for today is stored.
    sdays = data.setdefault("silver_days", {})
    sprev = sdays[max(sdays)] if sdays else None
    if silver is not None and not (10 <= silver <= 5000 and (not sprev or abs(silver - sprev) / sprev <= 0.4)):
        print(f"silver {silver} looks wrong (previous {sprev}), ignored")
        silver = None
    silver_new = silver is not None and sdays.get(today) != silver

    slot = "m" if now.hour < 12 else "a" if now.hour < 17 else "e"

    if data["today"].get("date") != today:
        data["today"] = {"date": today, "m": None, "a": None, "e": None}
    elif data["today"].get(slot) == rate and days.get(today) == rate and bool(data["today"].get("v")) == verified and not silver_new:
        print(f"Rate unchanged ({rate}); nothing to save.")
        return
    data["today"][slot] = rate
    # v: this rate was read from akgsma.com (the official board), dated today
    data["today"]["v"] = verified
    if verified and r18:
        data["today"]["r18"] = r18
    else:
        data["today"].pop("r18", None)
    days[today] = rate
    if silver is not None:
        sdays[today] = silver
        data["silver_days"] = dict(sorted(sdays.items())[-400:])
    # keep every day's morning / afternoon / evening rates, so the page can show how a day moved
    slots = data.setdefault("slots", {})
    slots[today] = {k: v for k, v in data["today"].items() if k in ("m", "a", "e") and v}
    data["slots"] = dict(sorted(slots.items())[-400:])
    data["days"] = dict(sorted(days.items()))
    data["updated"] = now.isoformat(timespec="minutes")

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"Saved {today} ({slot}): {rate}" + (" [AKGSMA verified]" if verified else ""))
    try:  # refresh the title, description and summary text that search engines read
        import seo
        seo.refresh(data)
    except Exception as exc:  # never lose a saved rate because of the SEO step
        print(f"SEO refresh skipped: {exc}")


if __name__ == "__main__":
    main()
