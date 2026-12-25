"""One place for purity and pavan arithmetic, used by every page generator.

Rounding policy (matches what the home page shows):
  1. The 22K board rate (whole rupees per gram) is the single source value.
  2. Per-gram rate for any purity = round half up (22K rate x karat / 22), to whole rupees.
     Exception: today's 18K is the AKGSMA board figure saved in data.json, when there is one.
  3. Everything else is derived from that DISPLAYED per-gram figure: 1 pavan = 8 g, so pavan = per-gram x 8;
     any weight = per-gram x grams. Rounding happens once, in step 2, never again.
Jewellery bills (making charge, GST) are separate estimates built on these gold values."""
import json
import math
import os

GRAMS_PER_PAVAN = 8
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


def board18():
    """(date, 22K, 18K) of today's saved AKGSMA board rates; 18K is None when the board's figure was not read."""
    try:
        with open(DATA, encoding="utf-8") as fh:
            t = json.load(fh)["today"]
        return t.get("date"), t.get("e") or t.get("a") or t.get("m"), t.get("r18")
    except (OSError, ValueError, KeyError):
        return None, None, None


def _half_up(x):
    return int(math.floor(x + 0.5))


def gram(rate22, karat=22):
    """Whole-rupee rate per gram: for today's 18K the AKGSMA board figure, otherwise worked out from the 22K rate."""
    if karat == 18:
        _, r22, r18 = board18()
        if r18 and rate22 == r22:
            return int(r18)
    return computed(rate22, karat)


def computed(rate22, karat=22):
    """Per-gram rate worked out from the 22K rate by purity (used for past days)."""
    return _half_up(rate22 * karat / 22)


def pavan(rate22, karat=22):
    """Rate for 1 pavan (8 g): the displayed per-gram rate times 8."""
    return gram(rate22, karat) * GRAMS_PER_PAVAN


def weight(rate22, karat, grams):
    """Gold value for any weight in grams, from the displayed per-gram rate."""
    return gram(rate22, karat) * grams
