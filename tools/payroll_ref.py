"""Exact reference model of Cameroonian payroll withholding (2026), mirroring LeanLaw/Cm/Payroll.lean.

Every function takes the gross monthly salary `s` in whole francs and uses integer arithmetic only, in the same scaled
units as the Lean file, so the two can be compared value for value:
  * annual taxable income x 1 000           (taxable_*)
  * annual IRPP x 100 000                   (tax69, note_annual5)
  * monthly amounts x 12 000 000            (*12e7, net12e7)

Assumptions (stated, not in the texts): salary paid 12 times a year; basic salary = gross salary (TDL base); no benefits
in kind, no other income, no exempt allowances.

Usage: python -I tools/payroll_ref.py [max_salary]   prints the figures the Lean theorems state.
"""
import sys
from fractions import Fraction as F


def tax69(x):
    """CGI art. 69 (1) on annual taxable income x 1 000; returns annual tax x 100 000."""
    if x <= 0:
        return 0
    if x <= 2_000_000_000:
        return 10 * x
    if x <= 3_000_000_000:
        return 20_000_000_000 + 15 * (x - 2_000_000_000)
    if x <= 5_000_000_000:
        return 35_000_000_000 + 25 * (x - 3_000_000_000)
    return 85_000_000_000 + 35 * (x - 5_000_000_000)


def taxable_statute(s):
    """Arts. 29, 34; Décret 2016/072 arts. 3-4: 12 s - min(30 % x 12 s, 4 800 000) - 4.2 % x 12 min(s, 750 000) - 500 000."""
    return 12_000 * s - min(3_600 * s, 4_800_000_000) - 504 * min(s, 750_000) - 500_000_000


def taxable_schedule(s):
    """The method the DGI schedule (BAREME IRPP_DSSI) fits: 30 % uncapped; CNPS deduction min(4.2 % s, 75 000) a month."""
    return 12_000 * s - 3_600 * s - min(504 * s, 900_000_000) - 500_000_000


def note_monthly5(s):
    """The DGI note's formula (CGI 2026 FR pdf pp. 904-905), monthly x 100 000, as printed (no floor at 0)."""
    if s <= 62_000:
        return 0
    if s <= 310_000:
        return 7_000 * s - 280 * min(s, 300_000) - 416_670_000
    if s <= 429_000:
        return 1_669_300_000 + 10_500 * (s - 310_000)
    if s <= 667_000:
        return 2_918_800_000 + 17_500 * (s - 429_000)
    return 7_083_000_000 + 24_500 * (s - 667_000)


def note_annual5(s):
    return 12 * note_monthly5(s)


RAV = [(50_000, 0), (100_000, 750), (200_000, 1_950), (300_000, 3_250), (400_000, 4_550), (500_000, 5_850),
       (600_000, 7_150), (700_000, 8_450), (800_000, 9_750), (900_000, 11_050), (1_000_000, 12_350)]


def rav(s):
    """Ordonnance 89/004 art. 3 (5): monthly flat amount by gross monthly salary."""
    for hi, v in RAV:
        if s <= hi:
            return v
    return 13_000


TDL = [(61_999, 0), (75_000, 3_000), (100_000, 6_000), (125_000, 9_000), (150_000, 12_000), (200_000, 15_000),
       (250_000, 18_000), (300_000, 24_000), (500_000, 27_000)]


def tdl_annual(s):
    """CGI art. C 86 a: annual amount by basic monthly salary (taken = gross)."""
    for hi, v in TDL:
        if s <= hi:
            return v
    return 30_000


def net12e7(s):
    """Take-home pay x 12 000 000, monthly: s - CNPS - IRPP - CAC - CFC - RAV - TDL/12 (statute, exact, unrounded)."""
    t = tax69(taxable_statute(s))          # annual IRPP x 1e5 = monthly IRPP x 1.2e6
    return (12_000_000 * s
            - 504_000 * min(s, 750_000)       # CNPS 4.2 % of min(s, 750 000)
            - 10 * t                          # IRPP
            - t                               # CAC = 10 % of IRPP
            - 120_000_000 * (s // 1_000)      # CFC 1 % of the base rounded down to the thousand
            - 12_000_000 * rav(s)
            - 1_000_000 * tdl_annual(s))


def monthly(x5):
    """annual x 1e5 -> monthly francs (Fraction)."""
    return F(x5, 1_200_000)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 3_200_000

    # D2a: note vs statute up to 750 000
    worst, arg, below = None, None, []
    for s in range(62_001, 750_001):
        d = note_annual5(s) - tax69(taxable_statute(s))
        if d < 0:
            below.append(s)
        if worst is None or d > worst:
            worst, arg = d, s
    print(f"note - statute on [62 001, 750 000]: max {float(monthly(worst)):,.4f} F/month at s = {arg:,}"
          f" (annual x1e5 = {worst}); note < statute at {len(below)} salaries"
          + (f": {below[0]:,}..{below[-1]:,}" if below else ""))
    for s in (62_001, 62_004, 62_005, 500_000, 667_000, 667_001, 750_000):
        print(f"   s={s:>9,}: note {float(F(note_monthly5(s), 100_000)):>12,.3f}   statute {float(monthly(tax69(taxable_statute(s)))):>12,.3f}")

    # D2b: schedule method vs statute
    print("schedule method vs statute:")
    for s in (750_000, 750_001, 1_000_000, 1_500_000, 2_000_000, 3_000_000):
        a, b = tax69(taxable_statute(s)), tax69(taxable_schedule(s))
        print(f"   s={s:>9,}: statute {float(monthly(a)):>12,.3f}  schedule-method {float(monthly(b)):>12,.3f}"
              f"  gap {float(monthly(a - b)):>10,.3f}  (annual x1e5: {a} - {b} = {a - b})")

    # D3: dead zones of take-home pay (salaries that earn less than some lower salary)
    zones, best, best_s, start = [], None, None, None
    for s in range(0, top + 1):
        n = net12e7(s)
        if best is not None and n < best:
            if start is None:
                start, peak_s = s, best_s
        else:
            if start is not None:
                zones.append((peak_s, start, s - 1))
                start = None
            if best is None or n >= best:
                best, best_s = n, s
    if start is not None:
        zones.append((peak_s, start, top))
    big = [z for z in zones if z[2] - z[1] >= 50]
    print(f"dead zones up to {top:,}: {len(zones)} in all; {len(big)} of 50 F or more:")
    for p, a, b in big:
        low = min(range(a, b + 1), key=net12e7)
        depth = F(net12e7(p) - net12e7(low), 12_000_000)
        print(f"   from {a:>9,} to {b:>9,} ({b - a + 1:>5,} F wide): take-home below its level at {p:>9,};"
              f" deepest at {low:>9,}, {float(depth):>8,.2f} F/month less")
    small = [z for z in zones if z[2] - z[1] < 50]
    print(f"   + {len(small)} zones under 50 F wide (CFC rounding to the thousand, etc.)")


if __name__ == "__main__":
    main()
