"""Compare the DGI's published monthly IRPP schedule (BAREME IRPP_DSSI) with
(a) the statute as Lexifina reads it (CGI arts. 29, 34, 69; CNPS 4.2% up to 750 000/month), and
(b) the formula printed in the CGI's explanatory note (CNPS 2.8% capped at 300 000).
Usage: python -I bareme_fit.py <bareme_irpp.txt>"""
import re
import sys
from collections import defaultdict

NUM = r"\d{1,3}(?: \d{3})*"
ROW = re.compile(rf"({NUM})\s+({NUM})\s+({NUM})\s+({NUM})")


def n(s):
    return int(s.replace(" ", ""))


def annual_tax(t):
    """CGI art. 69: 10% to 2M, 15% to 3M, 25% to 5M, 35% above (annual taxable income)."""
    bands = [(2_000_000, 0.10), (3_000_000, 0.15), (5_000_000, 0.25), (float("inf"), 0.35)]
    tax, lo = 0.0, 0
    for hi, r in bands:
        if t > lo:
            tax += (min(t, hi) - lo) * r
        lo = hi
    return tax


def statute(s, cnps_rate=0.042, cnps_cap=750_000, frais_cap_m=400_000, abatt_m=500_000 / 12):
    frais = min(0.30 * s, frais_cap_m)
    cnps = cnps_rate * min(s, cnps_cap)
    taxable_m = max(0.0, s - frais - cnps - abatt_m)
    return annual_tax(12 * taxable_m) / 12


def note(s):
    """The note's algorithm as printed (Sbm = gross monthly salary)."""
    if s <= 62_000:
        return 0.0
    if s <= 310_000:
        return max(0.0, (s * 0.70 - min(s, 300_000) * 0.028 - 41_667) * 0.10)
    if s <= 429_000:
        return 16_693 + (s - 310_000) * 0.70 * 0.15
    if s <= 667_000:
        return 29_188 + (s - 429_000) * 0.70 * 0.25
    return 70_830 + (s - 667_000) * 0.70 * 0.35


def main():
    text = open(sys.argv[1], "rb").read().decode("utf-8", errors="replace")
    rows = {}
    for line in text.splitlines():
        for m in ROW.finditer(line):
            s, irpp, cac = n(m.group(1)), n(m.group(2)), n(m.group(3))
            # keep rows that look like (salary, IRPP, CAC=10% of IRPP)
            if 50_000 <= s <= 5_000_000 and s % 250 == 0 and irpp > 0 and abs(cac - irpp / 10) <= 1.01:
                rows[s] = irpp
    print(f"parsed {len(rows)} schedule rows with CAC = 10% IRPP")
    bands = [(0, 310_000), (310_000, 429_000), (429_000, 667_000), (667_000, 750_000),
             (750_000, 1_333_334), (1_333_334, 5_000_001)]
    stat = defaultdict(lambda: [0, 0, 0, 0.0, 0.0])
    for s, irpp in sorted(rows.items()):
        b = next(b for b in bands if b[0] < s <= b[1])
        st, no = statute(s), note(s)
        e = stat[b]
        e[0] += 1
        e[1] += abs(irpp - st) <= 1
        e[2] += abs(irpp - no) <= 1
        e[3] = max(e[3], abs(irpp - st))
        e[4] = max(e[4], abs(irpp - no))
    print(f"{'monthly gross band':>24} {'rows':>5} {'=statute':>9} {'=note':>6} {'max|Δ statute|':>15} {'max|Δ note|':>12}")
    for b in bands:
        e = stat[b]
        if e[0]:
            print(f"{b[0]:>11,}–{b[1]:<12,} {e[0]:>5} {e[1]:>9} {e[2]:>6} {e[3]:>15,.0f} {e[4]:>12,.0f}")
    print("\nspot checks (schedule | statute | note):")
    for s in [100_000, 150_000, 250_000, 300_000, 400_000, 500_000, 600_000, 700_000, 750_000, 1_000_000, 1_500_000, 2_000_000]:
        print(f"  {s:>9,}: {rows.get(s, '—')!s:>8} | {statute(s):>10,.0f} | {note(s):>10,.0f}")
    # the note's own seam at 667 000
    print(f"\nnote at 667 000 (band 3): {29_188 + (667_000 - 429_000) * 0.70 * 0.25:,.1f}; "
          f"at 667 001 (band 4): {note(667_001):,.1f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
