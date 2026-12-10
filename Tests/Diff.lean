import LeanLaw
open LeanLaw.Cm.Payroll
/-! Differential check against `tools/payroll_ref.py`: prints s, statute IRPP, schedule IRPP, note, take-home, for every
salary 0, 997, 1 994, … up to 3 200 000 and the band edges. Run: `python -I tools/diff_check.py`. -/
def edges : List Int := [49999, 50000, 50001, 61999, 62000, 62001, 62005, 75000, 75001, 100000, 100001, 249999, 250000,
  250001, 300000, 300001, 310000, 310001, 429000, 429001, 499999, 500000, 500001, 667000, 667001, 750000, 750001,
  1000000, 1000001, 1333333, 1333334, 1785714, 1785715, 2000000, 3000000]
def grid : List Int := (List.range 3210).map (fun (i : Nat) => (Int.ofNat i) * 997) ++ edges
#eval do
  for s in grid do
    IO.println s!"{s},{tax69 (taxableStatute s)},{tax69 (taxableSchedule s)},{noteMonthly5 s},{net12e7 s}"
