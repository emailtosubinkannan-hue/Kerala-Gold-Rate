"""One place for purity and pavan arithmetic, used by every page generator.

Rounding policy (matches what the home page shows):
  1. The 22K board rate (whole rupees per gram) is the single source value.
  2. Per-gram rate for any purity = round half up (22K rate x karat / 22), to whole rupees.
  3. Everything else is derived from that DISPLAYED per-gram figure: 1 pavan = 8 g, so pavan = per-gram x 8;
     any weight = per-gram x grams. Rounding happens once, in step 2, never again.
Jewellery bills (making charge, GST) are separate estimates built on these gold values."""
import math

GRAMS_PER_PAVAN = 8


def _half_up(x):
    return int(math.floor(x + 0.5))


def gram(rate22, karat=22):
    """Whole-rupee rate per gram for the given karat, from the 22K rate."""
    return _half_up(rate22 * karat / 22)


def pavan(rate22, karat=22):
    """Rate for 1 pavan (8 g): the displayed per-gram rate times 8."""
    return gram(rate22, karat) * GRAMS_PER_PAVAN


def weight(rate22, karat, grams):
    """Gold value for any weight in grams, from the displayed per-gram rate."""
    return gram(rate22, karat) * grams
