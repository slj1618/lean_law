/-!
# Cameroon payroll, 2026: the statute, the DGI's note, and the DGI schedule's method

Functions of the gross monthly salary `s` in whole francs, in exact integer arithmetic (no rounding). Units:

* `taxableStatute`, `taxableSchedule`: annual taxable wage income × 1 000
* `tax69`, `noteAnnual5`: annual IRPP × 100 000 (so monthly francs × 1 200 000)
* `noteMonthly5`: the note's monthly IRPP × 100 000
* `net12e7`: monthly take-home pay × 12 000 000

Sources, pinned by SHA-256 in `sources/manifest.json`: CGI édition officielle 2026 (FR) and 2026 Official Edition (EN);
the DGI schedule "BAREME IRPP_DSSI". The French and English texts of every provision used here give the same figures
(`research/2026-12-10-cgi-2026-checks.md`).

Assumptions, not in the texts: paid twelve times a year; basic salary (TDL base) = gross salary; wages only, no benefits
in kind, no exempt allowances. CNPS: Décret n° 2016/072 (`cnps-decret-2016-072`, certified copy on cnps.cm), art. 3
« 4,2 % à la charge du travailleur », art. 4 « plafond des rémunérations de sept cent cinquante mille (750.000) francs
par mois ».

`tools/payroll_ref.py` computes the same functions in the same units, value for value.
-/

namespace LeanLaw.Cm.Payroll

/-! ## Definitions -/

/-- CGI art. 69 (1): « De 0 à 2 000 000 … 10 % ; De 2 000 001 à 3 000 000 … 15 % ; De 3 000 001 à 5 000 000 … 25 % ;
Plus de 5 000 000 … 35 % ». Input: annual taxable income × 1 000. Output: annual tax × 100 000. -/
def tax69 (x : Int) : Int :=
  if x ≤ 0 then 0
  else if x ≤ 2000000000 then 10 * x
  else if x ≤ 3000000000 then 20000000000 + 15 * (x - 2000000000)
  else if x ≤ 5000000000 then 35000000000 + 25 * (x - 3000000000)
  else 85000000000 + 35 * (x - 5000000000)

/-- The statute: CGI art. 34 (30 % professional expenses on the gross, « plafonné à FCFA quatre millions huit cent mille
(4 800 000) par an », and the CNPS pension contributions), art. 29 (abatement of 500 000 a year), Décret n° 2016/072
(4,2 % of pay up to 750 000 a month). Annual taxable income × 1 000. -/
def taxableStatute (s : Int) : Int :=
  12000 * s - min (3600 * s) 4800000000 - 504 * min s 750000 - 500000000

/-- The method the DGI's published schedule follows: all 12 235 printed amounts are within 0,54 F of it
(`tools/bareme_check.py`). 30 % expenses with no cap, and a CNPS deduction of 4,2 % of the whole salary capped at
75 000 a month. -/
def taxableSchedule (s : Int) : Int :=
  12000 * s - 3600 * s - min (504 * s) 900000000 - 500000000

/-- The DGI's « Note explicative sur l'utilisation du barème de l'IRPP » (CGI 2026, FR pdf pp. 904–905, EN p. 618),
as printed: up to 62 000: 0; « (Sbm * 70 % - Sbm * 2,8 % - 41,667) * 10 % » to 310 000, the 2,8 % applying to the salary
« plafonné à 300 000 »; « 16 693 + (Sbm - 310 000) * 70 % * 15 % » to 429 000; « 29 188 + (Sbm - 429 000) * 70 % * 25 % »
to 667 000; « 70 830 + (Sbm - 667 000) * 70 % * 35 % » above. Monthly IRPP × 100 000. -/
def noteMonthly5 (s : Int) : Int :=
  if s ≤ 62000 then 0
  else if s ≤ 310000 then 7000 * s - 280 * min s 300000 - 416670000
  else if s ≤ 429000 then 1669300000 + 10500 * (s - 310000)
  else if s ≤ 667000 then 2918800000 + 17500 * (s - 429000)
  else 7083000000 + 24500 * (s - 667000)

/-- The note's withholding over a year, in the units of `tax69`. -/
def noteAnnual5 (s : Int) : Int := 12 * noteMonthly5 s

/-- Ordonnance n° 89/004 art. 3 (5) (as modified by LF 2003/017): monthly flat amount by gross monthly salary. -/
def rav (s : Int) : Int :=
  if s ≤ 50000 then 0
  else if s ≤ 100000 then 750
  else if s ≤ 200000 then 1950
  else if s ≤ 300000 then 3250
  else if s ≤ 400000 then 4550
  else if s ≤ 500000 then 5850
  else if s ≤ 600000 then 7150
  else if s ≤ 700000 then 8450
  else if s ≤ 800000 then 9750
  else if s ≤ 900000 then 11050
  else if s ≤ 1000000 then 12350
  else 13000

/-- CGI art. C 86 a: annual amount by basic monthly salary, from « compris entre 62 000 et 75 000 F CFA : 3 000 » to
« supérieur à 500 000 F CFA : 30 000 ». -/
def tdlAnnual (s : Int) : Int :=
  if s < 62000 then 0
  else if s ≤ 75000 then 3000
  else if s ≤ 100000 then 6000
  else if s ≤ 125000 then 9000
  else if s ≤ 150000 then 12000
  else if s ≤ 200000 then 15000
  else if s ≤ 250000 then 18000
  else if s ≤ 300000 then 24000
  else if s ≤ 500000 then 27000
  else 30000

/-- Monthly take-home pay × 12 000 000 under the statute, before any rounding: the salary less CNPS (4,2 % of at most
750 000), IRPP, CAC (10 % of IRPP, CGI art. 71), Crédit Foncier (1 % of the base « arrondie au millier de F CFA
inférieur », Loi 77-10 art. 6), RAV and one twelfth of the TDL. -/
def net12e7 (s : Int) : Int :=
  12000000 * s - 504000 * min s 750000 - 11 * tax69 (taxableStatute s)
    - 120000000 * (s / 1000) - 12000000 * rav s - 1000000 * tdlAnnual s

/-! ## The bracket function -/

theorem tax69_cases (x : Int) :
    (x ≤ 0 ∧ tax69 x = 0) ∨
    (0 < x ∧ x ≤ 2000000000 ∧ tax69 x = 10 * x) ∨
    (2000000000 < x ∧ x ≤ 3000000000 ∧ tax69 x = 20000000000 + 15 * (x - 2000000000)) ∨
    (3000000000 < x ∧ x ≤ 5000000000 ∧ tax69 x = 35000000000 + 25 * (x - 3000000000)) ∨
    (5000000000 < x ∧ tax69 x = 85000000000 + 35 * (x - 5000000000)) := by
  unfold tax69
  split <;> (try split) <;> (try split) <;> (try split) <;> omega

theorem tax69_mono {x y : Int} (h : x ≤ y) : tax69 x ≤ tax69 y := by
  have hx := tax69_cases x
  have hy := tax69_cases y
  omega

theorem tax69_strictMono {x y : Int} (hx0 : 0 < y) (h : x < y) : tax69 x < tax69 y := by
  have hx := tax69_cases x
  have hy := tax69_cases y
  omega

/-! ## Statute vs the DGI schedule's method -/

/-- Up to 750 000 a month the schedule's method and the statute compute the same taxable income, at every salary. -/
theorem schedule_eq_statute (s : Int) (h0 : 0 ≤ s) (h1 : s ≤ 750000) :
    taxableSchedule s = taxableStatute s := by
  unfold taxableSchedule taxableStatute
  omega

/-- Above 750 000 the schedule's method computes a lower taxable income at every salary… -/
theorem schedule_lt_statute (s : Int) (h : 750000 < s) : taxableSchedule s < taxableStatute s := by
  unfold taxableSchedule taxableStatute
  omega

/-- …and so withholds strictly less IRPP than the statute, at every salary above 750 000. -/
theorem schedule_withholds_less (s : Int) (h : 750000 < s) :
    tax69 (taxableSchedule s) < tax69 (taxableStatute s) := by
  apply tax69_strictMono _ (schedule_lt_statute s h)
  unfold taxableStatute
  omega

/-- How much less: 3 675 F a month at 1 000 000 (1 200 000 units = 1 F a month). -/
theorem schedule_gap_1M :
    tax69 (taxableStatute 1000000) - tax69 (taxableSchedule 1000000) = 3675 * 1200000 := by decide

/-- 85 225 F a month at 2 000 000. -/
theorem schedule_gap_2M :
    tax69 (taxableStatute 2000000) - tax69 (taxableSchedule 2000000) = 85225 * 1200000 := by decide

/-- Above 1 785 714 a month the gap is exactly 10,5 % of the salary less 124 775 F, every month: it never closes. -/
theorem schedule_gap_formula (s : Int) (h : 1785714 < s) :
    tax69 (taxableStatute s) - tax69 (taxableSchedule s) = 126000 * s - 124775 * 1200000 := by
  have a := tax69_cases (taxableStatute s)
  have b := tax69_cases (taxableSchedule s)
  unfold taxableStatute taxableSchedule at *
  omega

/-! ## Statute vs the DGI's note -/

/-- From 62 005 to 750 000 a month the note withholds at least as much as the statute, at every salary. -/
theorem note_ge_statute (s : Int) (h1 : 62005 ≤ s) (h2 : s ≤ 750000) :
    tax69 (taxableStatute s) ≤ noteAnnual5 s := by
  have hc := tax69_cases (taxableStatute s)
  unfold taxableStatute at hc
  unfold noteAnnual5 noteMonthly5 taxableStatute
  repeat' split
  all_goals omega

/-- The excess is largest at 750 000: 8 023,33 F a month (9 628 000 000 units / 1 200 000). -/
theorem note_excess_le (s : Int) (h1 : 62001 ≤ s) (h2 : s ≤ 750000) :
    noteAnnual5 s - tax69 (taxableStatute s) ≤ 9628000000 := by
  have hc := tax69_cases (taxableStatute s)
  unfold taxableStatute at hc
  unfold noteAnnual5 noteMonthly5 taxableStatute
  repeat' split
  all_goals omega

theorem note_excess_at_750k : noteAnnual5 750000 - tax69 (taxableStatute 750000) = 9628000000 := by decide

/-- Example: at 500 000 the note withholds 41 613 F, the statute 38 500 F. -/
theorem note_vs_statute_500k :
    noteMonthly5 500000 = 41613 * 100000 ∧ tax69 (taxableStatute 500000) = 38500 * 1200000 := by decide

/-- The note's own seam: its withholding falls by 7,755 F when pay rises from 667 000 to 667 001 (its third band ends at
70 838, its fourth starts from 70 830). -/
theorem note_seam : noteMonthly5 667001 + 775500 = noteMonthly5 667000 := by decide

/-- Just above 62 000 the note's formula is negative: −0,2328 F at 62 001. -/
theorem note_negative : noteMonthly5 62001 = -23280 := by decide

/-! ## Dead zones: salaries that take home less than a lower salary -/

/-- TDL band at 250 000 (the cliff Lexifina reports): every salary from 250 000 to 250 574 takes home less than 249 999. -/
theorem deadZone_250k (s : Int) (h1 : 250000 ≤ s) (h2 : s ≤ 250574) : net12e7 s < net12e7 249999 := by
  rw [show net12e7 249999 = 2624969372560 by decide]
  have hc := tax69_cases (taxableStatute s)
  unfold taxableStatute at hc
  unfold net12e7 rav tdlAnnual taxableStatute
  repeat' split
  all_goals omega

theorem deadZone_250k_ends : net12e7 249999 ≤ net12e7 250575 := by decide

/-- RAV and TDL bands together at 500 000: the widest zone, 2 033 F, every salary from 500 000 to 502 032. -/
theorem deadZone_500k (s : Int) (h1 : 500000 ≤ s) (h2 : s ≤ 502032) : net12e7 s < net12e7 499999 := by
  rw [show net12e7 499999 = 5082710675400 by decide]
  have hc := tax69_cases (taxableStatute s)
  unfold taxableStatute at hc
  unfold net12e7 rav tdlAnnual taxableStatute
  repeat' split
  all_goals omega

theorem deadZone_500k_ends : net12e7 499999 ≤ net12e7 502033 := by decide

end LeanLaw.Cm.Payroll
