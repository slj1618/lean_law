import LeanLaw
open LeanLaw.Cm.Payroll
/-! Every theorem must depend only on Lean's standard axioms (propext, Classical.choice, Quot.sound):
no `sorryAx`, no `Lean.ofReduceBool` (native_decide). Run: `lake env lean Tests/Axioms.lean`. -/
#print axioms tax69_cases
#print axioms tax69_mono
#print axioms tax69_strictMono
#print axioms schedule_eq_statute
#print axioms schedule_lt_statute
#print axioms schedule_withholds_less
#print axioms schedule_gap_1M
#print axioms schedule_gap_2M
#print axioms schedule_gap_formula
#print axioms note_ge_statute
#print axioms note_excess_le
#print axioms note_excess_at_750k
#print axioms note_vs_statute_500k
#print axioms note_seam
#print axioms note_negative
#print axioms deadZone_250k
#print axioms deadZone_250k_ends
#print axioms deadZone_500k
#print axioms deadZone_500k_ends
