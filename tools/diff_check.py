"""Differential check: the Lean definitions (Tests/Diff.lean) against tools/payroll_ref.py, value for value.
Usage: python -I tools/diff_check.py   (needs `lake` on PATH)"""
import importlib.util
import subprocess
import sys

spec = importlib.util.spec_from_file_location("p", "tools/payroll_ref.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
out = subprocess.run(["lake", "env", "lean", "Tests/Diff.lean"], capture_output=True, text=True, check=True).stdout
n = bad = 0
for line in out.strip().splitlines():
    s, a, b, c, d = map(int, line.split(","))
    want = (p.tax69(p.taxable_statute(s)), p.tax69(p.taxable_schedule(s)), p.note_monthly5(s), p.net12e7(s))
    n += 1
    if (a, b, c, d) != want:
        bad += 1
        print("MISMATCH", s, (a, b, c, d), want)
print(f"{n} salaries compared, {bad} mismatches")
sys.exit(1 if bad or n == 0 else 0)
