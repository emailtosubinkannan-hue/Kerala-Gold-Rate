"""Run: python3 tests/test_consistency.py   (from the repo root, after python3 seo.py)
Checks the shared rounding policy and that every page shows the same 22K/24K/18K per-gram and per-pavan figures."""
import json, re, sys, os, glob
sys.path.insert(0, os.getcwd())
import ratecalc as rc

fails = []
def check(name, cond, detail=""):
    if not cond:
        fails.append(f"FAIL {name} {detail}")

# --- unit tests -------------------------------------------------------------
check("pavan=8g", rc.pavan(11685, 22) == 11685 * 8)
check("24K gram", rc.gram(11685, 24) == 12747)             # 12747.27
check("18K gram", rc.gram(11685, 18) == 9560)              # 9560.45
check("24K pavan from displayed gram", rc.pavan(11685, 24) == 101976)
check("18K pavan from displayed gram", rc.pavan(11685, 18) == 76480)
check("half rounds up", rc.gram(11, 22) == 11 and rc._half_up(2.5) == 3 and rc._half_up(0.5) == 1 and rc._half_up(1.4999) == 1)
check("weight 10g", rc.weight(11685, 24, 10) == 127470)
for r in range(9000, 15000, 7):                       # reconcile for many rates
    for k in (22, 24, 18):
        check(f"reconcile {r} {k}", rc.pavan(r, k) == rc.gram(r, k) * 8)
        check(f"monotonic {r}", rc.gram(r, 24) >= rc.gram(r, 22) >= rc.gram(r, 18))

# --- cross-page tests on built HTML ------------------------------------------
d = json.load(open("data.json"))
today = sorted(d["days"])[-1]; rate = d["days"][today]
want = {k: (rc.gram(rate, k), rc.pavan(rate, k)) for k in (22, 24, 18)}
def inr(n):
    s = str(int(n)); 
    if len(s) <= 3: return s
    h, t = s[:-3], s[-3:]; parts = []
    while len(h) > 2: parts.insert(0, h[-2:]); h = h[:-2]
    if h: parts.insert(0, h)
    return ",".join(parts + [t])
def txt(f): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", open(f).read()))
for f in ("index.html", "gold-rate-1-gram-22k-today.html", "gold-rate-1-pavan-kerala.html", "gold-rate-kochi.html"):
    t = txt(f)
    for k, (g, p) in want.items():
        if k == 22 and f == "index.html": continue
        check(f"{f} {k}K gram", f"₹{inr(g)}" in t, inr(g))
        if f not in ("gold-rate-kochi.html", "index.html"):   # district pages and the home page have no 24K/18K pavan line
            check(f"{f} {k}K pavan", f"₹{inr(p)}" in t, inr(p))
    # no near-miss pavan values (off by a few rupees) for 24K/18K
    for k in (24, 18):
        g = want[k][0]; bad = [inr(g * 8 + e) for e in range(-8, 9) if e and inr(g * 8 + e) != inr(g * 8)]
        for b in bad: check(f"{f} stray {k}K pavan {b}", f"₹{b} " not in t + " ")
# Gulf pages: Kerala comparison equals today's rate
for f in glob.glob("*-gold-rate-today.html") + ["gold-rate-dubai-vs-kerala.html"]:
    t = txt(f)
    if "Kerala" in t and "Gulf shop rate:" in t:
        check(f"{f} kerala rate", f"₹{inr(rate)}" in t, inr(rate))
        check(f"{f} stamp separates sources", "Exchange rate:" in t)
print("\n".join(fails) if fails else "all consistency tests passed")
sys.exit(1 if fails else 0)
