"""Check every row of the DGI schedule (data/bareme-irpp-dssi.csv, from tools/bareme_parse.py) column by column against
(a) the statute and (b) the method fitted to the schedule (taxable = 70 % of gross - min(4,2 % gross, 75 000) - 500 000/12).

IRPP is compared after rounding to the franc (half up); CAC as 10 % of the printed IRPP; CCF (employee Crédit Foncier) as
1 % of the gross (schedule practice) and as 1 % of the gross rounded down to the thousand (Loi 77-10 art. 6 (3)); CRTV
against Ordonnance 89/004 art. 3 (5).

Usage: python -I tools/bareme_check.py data/bareme-irpp-dssi.csv
"""
import csv
import importlib.util
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

spec = importlib.util.spec_from_file_location("p", Path(__file__).with_name("payroll_ref.py"))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


def half_up(x):
    """Round a non-negative Fraction to the nearest integer, halves up."""
    return int((x + F(1, 2)) // 1)


def irpp_monthly(taxable_x1000):
    """Monthly IRPP in francs (Fraction) from annual taxable x 1 000."""
    return F(p.tax69(taxable_x1000), 1_200_000)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rows = {}
    for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
        s = int(r["base"])
        vals = tuple(int(r[c]) for c in ("irpp", "cac", "ccf", "c5", "c6", "crtv"))
        if s in rows and rows[s][1] != vals:
            print(f"conflicting duplicate rows for {s}: {rows[s]} vs {vals}")
        rows[s] = (int(r["page"]), vals)
    print(f"{len(rows)} distinct salaries, {min(rows):,} to {max(rows):,}")

    checks = Counter()
    first_bad = {}

    def tally(name, ok, s, got, want):
        checks[(name, ok)] += 1
        if not ok and name not in first_bad:
            first_bad[name] = (s, got, want)

    gap_examples = []
    for s, (page, (irpp, cac, ccf, c5, c6, crtv)) in sorted(rows.items()):
        sched = half_up(irpp_monthly(p.taxable_schedule(s)))
        stat = half_up(irpp_monthly(p.taxable_statute(s)))
        tally("IRPP = fitted method (rounded)", irpp == sched, s, irpp, sched)
        tally("IRPP = statute (rounded)", irpp == stat, s, irpp, stat)
        tally("CAC = 10 % of printed IRPP (rounded)", cac == half_up(F(irpp, 10)), s, cac, half_up(F(irpp, 10)))
        tally("CCF = 1 % of gross (rounded)", ccf == half_up(F(s, 100)), s, ccf, half_up(F(s, 100)))
        tally("CCF = 1 % of gross rounded down to 1 000 (statute)", ccf == (s // 1000) * 10, s, ccf, (s // 1000) * 10)
        tally("col 5 = 1 % of gross (rounded)", c5 == half_up(F(s, 100)), s, c5, half_up(F(s, 100)))
        tally("col 6 = 2,5 % of gross (rounded)", c6 == half_up(F(s * 25, 1000)), s, c6, half_up(F(s * 25, 1000)))
        tally("CRTV = Ordonnance 89/004 table", crtv == p.rav(s), s, crtv, p.rav(s))
        if s in (800_000, 1_000_000, 1_500_000, 2_000_000, 2_500_000, 3_000_000):
            gap_examples.append((s, irpp, stat))

    names = sorted({n for n, _ in checks})
    for n in names:
        ok, bad = checks[(n, True)], checks[(n, False)]
        extra = f"   first miss: {first_bad[n]}" if n in first_bad else ""
        print(f"  {n:<52} {ok:>6} match {bad:>6} differ{extra}")
    print("\nprinted IRPP vs statute (F a month):")
    for s, irpp, stat in gap_examples:
        print(f"  {s:>9,}: schedule {irpp:>9,}  statute {stat:>9,}  schedule withholds {stat - irpp:>8,} less")


if __name__ == "__main__":
    main()
