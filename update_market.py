#!/usr/bin/env python3
"""Market strip for the home page: writes market.json.

One Yahoo Finance chart request per symbol (the last daily bar is the latest price, the one before it is
the previous close). A symbol that fails keeps its old value, so one bad answer never empties the strip.
Run by the same GitHub Action as the gold-rate bot. The page shows the time of the last update.
"""
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

OUT = "market.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; KeralaGoldRateBot/1.0)", "Accept": "application/json"}

# id, Yahoo symbol, unit shown before the number, allowed price range (guards against bad data)
SYMBOLS = [
    ("sensex", "^BSESN", "", (5000, 500000)),
    ("nifty", "^NSEI", "", (2000, 200000)),
    ("crude", "CL=F", "$", (5, 400)),
    ("gold", "GC=F", "$", (300, 20000)),
    ("silver", "SI=F", "$", (3, 500)),
    ("usdinr", "INR=X", "₹", (40, 200)),
    ("sp500", "^GSPC", "", (500, 50000)),
    ("nasdaq", "^IXIC", "", (1000, 200000)),
    ("btc", "BTC-USD", "$", (100, 5000000)),
    ("eth", "ETH-USD", "$", (10, 500000)),
    ("eurinr", "EURINR=X", "₹", (40, 250)),
]


def fetch(symbol):
    last = None
    for host in ("query1", "query2"):
        try:
            url = "https://%s.finance.yahoo.com/v8/finance/chart/%s?range=5d&interval=1d" % (
                host, urllib.parse.quote(symbol))
            req = urllib.request.Request(url, headers=UA)
            raw = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace")
            return parse(json.loads(raw))
        except Exception as exc:  # network error, bad JSON, empty answer
            last = exc
    raise last


def parse(doc):
    """Return (latest price, previous close) from a Yahoo chart answer."""
    res = doc["chart"]["result"][0]
    closes = [c for c in res["indicators"]["quote"][0]["close"] if c is not None]
    price = res.get("meta", {}).get("regularMarketPrice")
    if price is None:
        price = closes[-1]
    prev = closes[-2] if len(closes) >= 2 else None
    # when the latest bar is the live price, the previous close is the bar before it
    if len(closes) >= 1 and abs(closes[-1] - price) > abs(price) * 0.2:
        prev = closes[-1]
    return float(price), (float(prev) if prev else None)


def main():
    try:
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
    except Exception:
        old = {}
    olditems = {i["id"]: i for i in old.get("items", [])}
    items, fresh = [], 0
    for key, sym, unit, (lo, hi) in SYMBOLS:
        try:
            price, prev = fetch(sym)
            if not (lo <= price <= hi):
                raise ValueError("price %s outside %s-%s" % (price, lo, hi))
            chg = (price - prev) if prev else 0.0
            pct = (chg / prev * 100) if prev else 0.0
            items.append({"id": key, "u": unit, "p": round(price, 4), "c": round(chg, 4), "d": round(pct, 2)})
            fresh += 1
        except Exception as exc:
            print("%s failed: %s" % (sym, str(exc)[:80]))
            if key in olditems:
                items.append(olditems[key])
    if not fresh:
        print("No symbol could be read; keeping the old file.")
        return 0
    now = datetime.now(timezone.utc).isoformat(timespec="minutes")
    new = {"updated": now, "items": items}
    if old and old.get("items") == items:
        print("Market unchanged.")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("Saved %s with %d of %d symbols fresh." % (OUT, fresh, len(SYMBOLS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
