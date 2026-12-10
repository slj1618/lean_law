# Cameroon payroll, proved: project plan

Draft, 10 December 2026. Builds on [DESIGN.md](DESIGN.md). Evidence:
[research/2026-12-10-cgi-2026-checks.md](research/2026-12-10-cgi-2026-checks.md).

**Status (10 Dec 2026):**
- **P0 done:** Lean 4.35.0 installed, vendored kernel builds.
- **P1 done:** every in-scope text located in both editions, all with the same figures, plus the CNPS decree (primary
  text, French only).
- **P4 done for payroll:** nine encodings with FR/EN quotes and page anchors (`encodings/cm/payroll/`), checked against
  the PDFs; Lean generated from them; the build checks French = English and that the proofs use the encoded rules.
- **D2 done:** the DGI schedule explained row by row (research note §7).
- **D3 done:** the 16 dead zones are proved to be the only ones (`dead_iff`); elsewhere a raise never costs 10 F or
  more (research note §12).
- 132 theorems, standard axioms only (`tools/audit.py`).

## 1. In one paragraph

Take the rules that decide a Cameroonian employee's take-home pay (IRPP, CAC, CNPS pension, Crédit Foncier, RAV, TDL),
encode each one twice, once from the French and once from the English official edition of the General Tax Code, and
let Lean prove three things over **every** salary, not samples: where the two language versions disagree; where the
statute, the DGI's explanatory note and the DGI's published withholding schedule disagree, and by how much; and every
salary range where a raise lowers take-home pay. Report to the DGI first, then publish in French and English.

## 2. Why this scope

The checks of 10 December found, in official 2026 documents:

- **French and English editions disagree on figures and scope.** Environmental tax: cement 2 500 vs 2 000 F/t; packaging
  15 F vs "15 thousand" F; the drinks taxed are « alcooliques et gazeuses » in French, "soft drinks and non-alcoholic
  beverages" in English. Both versions have the same status under the Constitution (art. 1), and national law has no
  rule saying which prevails.
- **The English edition contradicts itself.** It drops the art. 21 (1) c option from its consolidated text while its
  own reprinted circular describes the option, and it numbers one chapter two different ways.
- **Three official descriptions of salary withholding disagree.** The note printed in the CGI, addressed to payroll
  programmers, uses the pre-2016 CNPS parameters (2.8 % capped at 300 000). The DGI's schedule follows the statute up to
  750 000 a month (median gap 17 F) and neither text above it. At 500 000 a month: schedule and statute 38 500 F,
  note 41 613 F.
- **Cliffs exist.** TDL rises by 6 000 F a year when basic pay crosses 250 000 a month by one franc.

Payroll touches every formal-sector employee; its rules are thresholds and rates, which a proof can cover completely;
and lexifina/lean-tax-models (CC0) has a Cameroon payroll model to cross-check against.

## 3. Deliverables

| # | Question | Output |
|---|---|---|
| D1 | Do the French and English texts say the same thing? | Every in-scope provision proved equivalent, or a divergence with both texts quoted and the cases where they differ |
| D2 | Do statute, note and schedule agree? | For every monthly salary: each pair's difference, proved; where it is largest; who is over- or under-withheld |
| D3 | Does a raise ever lower take-home pay? | The complete list of salary ranges where it does, with the loss and the raise needed to recover, proved complete |
| D4 | Cheap, whole-code: do the two editions print the same figures? | A mechanical comparison of every number in every article of the CGI, French vs English (no Lean), as a list of candidates for review |
| R | Report | In French and English: findings, method, limits; data as CSV; the Lean and the tools |

D4 runs alongside the pilot from the start: it needs no Lean and may produce the most findings.

## 4. Scope

**In (tax year 2026, one salaried employee, wages only):**

| Item | Source |
|---|---|
| IRPP: abatement, 30 % professional expenses and their cap, CNPS deduction, brackets | CGI arts. 29, 34, 69 |
| CAC: 10 % of IRPP | CGI art. 71 |
| CNPS employee pension: rate and ceiling | Décret n° 2016/072 arts. 3, 4 (primary text to obtain) |
| Crédit Foncier, employee share | Loi n° 77-10 art. 6 (CGI annex) |
| RAV, monthly bands | Ordonnance n° 89/004 art. 3 (5) as amended (CGI annex) |
| TDL, employee bands, on basic monthly salary | CGI art. C 86 a |
| The DGI's explanatory note on the IRPP scale | CGI annex (FR pdf pp. 904–905; EN p. 618) |
| The DGI's withholding schedules | BAREME IRPP_DSSI, BAREME TDL_DSSI |

**Out of v1:** pensions and other income in the same category (art. 30); employer contributions (FNE, family benefits,
work accidents); households and dependants; self-employment; the TDL for patente payers (art. C 86 b); every other tax.

## 5. Approach

### 5.1 Texts and anchors

- Sources pinned by SHA-256 in `sources/manifest.json`; `tools/fetch.py` re-downloads and verifies.
- Extract each in-scope provision from both editions in reading order (the CGI is set in two columns; `pdftotext`
  without `-layout`, checked against the layout text). Record PDF page, character offsets and the full quote.
- Map French to English article numbers explicitly. They differ: 228 nonies is "228 h" or "228 i" in English.

### 5.2 Encoding

- Two encoders work separately and blind: one reads only the French, one only the English. Each encodes **what the text
  says, even where it looks wrong**. An encoder who silently fixes an error hides exactly what we are looking for.
- A third encoding comes from Lexifina's `CmTax` model, for a cross-check.
- Encodings are JSON in `encodings/cm/payroll/` (DESIGN.md §6), each rule with its anchor and its encoder.
- The DSSI schedule is data, not an encoding: its rows are parsed (`tools/bareme_fit.py` is the start) and checked row
  by row.

### 5.3 Lean: functions of a salary

Payroll outcomes are amounts computed from the salary, which DESIGN.md §4 left out of v1. This pilot needs them, so
the kernel gains one module (`LeanLaw/Core/Piecewise.lean`):

- **A piecewise-affine function on whole francs**: consecutive intervals with integer start points, each with a
  rational slope and intercept. Flat-amount tables (RAV, TDL) are pieces of slope 0. Composition with a monotone inner
  function stays piecewise-affine, so `IRPP(taxable(S))` and net pay are of this form.
- **Theorems**, all reducing a statement about every salary to a check of finitely many pieces:
  - `eq_iff_normal`: two functions are equal for every salary exactly when their merged normal forms are equal
    (D1: French ≡ English).
  - `mono_iff`: a function is non-decreasing exactly when every slope is ≥ 0 and every jump is ≥ 0 (D3).
  - `diff_bounds`: the maximum and minimum of a difference are attained at a start point or at infinity (D2).
- **What works already** (first build, 10 Dec): for statements about one band range at a time, no new machinery is
  needed. The functions are written as `if` chains in scaled integers; `split` takes every band, and `omega` closes each
  piece, `min` and `/ 1000` included. `Piecewise.lean` is still needed for statements that must cover *all* bands at once:
  D3's "this list of dead zones is complete", and D1's normal forms.
- **Arithmetic**: core Lean only, with amounts scaled to integers (rates have at most four decimals, so slopes are whole
  multiples of 1/10 000 F). Rounding conventions (half-up per component, floor to the thousand for CFC) are a separate
  declared layer. Results are stated exactly, and separately "up to k F of rounding".

### 5.4 The checks

1. **D1**: for each provision, French encoding ≡ English encoding (`eq_iff_normal`). Where not, Lean returns the first
   differing salary.
2. **D2**: statute vs note vs schedule. Statute and note are functions; the schedule is checked at each of its rows,
   then between rows if it states interpolation.
3. **D3**: `net(S) = S − CNPS − IRPP − CAC − CFC − RAV − TDL/12`, with the TDL on basic salary (taken equal to gross,
   as a stated assumption). Every negative jump is a cliff; the dead zone is the interval up to where net pay recovers.
4. **Cross-check**: our statute encoding vs Lexifina's `CmTax.person` at every start point and between them. Any
   difference is a bug on one side, resolved before anything is reported.

## 6. Phases

| Phase | Work | Done when |
|---|---|---|
| P0 Setup | Lean toolchain; vendor the kernel (DESIGN.md §2); `lake build` passes | builds clean, `audit.sh`-style check passes |
| P1 Texts | Obtain the CNPS decree; locate the RAV and CFC texts in both editions; extract and anchor every in-scope provision; FR↔EN article map | every in-scope provision has an anchored quote in both languages |
| P2 D4 | Whole-CGI number comparison, French vs English | candidate list produced and the first 50 reviewed by hand |
| P3 Kernel | `Piecewise.lean` with the three theorems; unit tests on hand cases (the TDL cliff, the note's 70 838 / 70 830 seam) | theorems proved, no `sorry` |
| P4 Encode | French and English encodings; note; schedule rows; Lexifina cross-check | encodings agree with each other, or every disagreement is explained |
| P5 Results | D1–D3 proved; the schedule above 750 000 explained or stated as unexplained | results reproduce from `lake build` and the tools |
| P6 Review | Practitioner review of every finding; disclosure to the DGI | review notes recorded; DGI contacted |
| P7 Publish | Report in French and English, data, code | published |

**First extension:** the 2027 finance law. LF 2026 was signed on 17 December 2025, so LF 2027 is likely due within
weeks. Check its French and English texts against each other and against the CGI 2027 edition when it appears. This
is DESIGN.md §11 (amendments) on a real, timely target.

## 7. People

| Role | Who | What |
|---|---|---|
| Direction, contacts | you | scope, priorities, relationships with the DGI and practitioners |
| Tax practitioner, ideally bilingual | to find (*expert-comptable* or *conseil fiscal*) | review the vocabulary and every finding; say which text governs in practice; settle disagreements between encoders |
| Engineering | Claude | extraction, tools, encodings (one of the two encoders), Lean kernel and proofs, report drafts |
| Second encoder | a person, or a model from another family | the other language's encoding, blind to the first |

The practitioner is the one role that cannot be skipped: the claim "the note departs from the statute" needs someone
who knows how the DGI and employers actually apply them.

## 8. Disclosure and publication

- The findings are drafting and consolidation issues in public documents, not ways to avoid tax. The cliffs are worth
  telling employers about.
- Send the DGI the findings and the method first, with time to respond, then publish. Their response goes in the
  report.
- Report in both languages. **Open source and public** (decision of 10 Dec 2026): code, encodings, data and notes under
  CC0 1.0 (`LICENSE`), like the vendored kernel. Official PDFs are not redistributed; `tools/fetch.py` downloads them
  from their publishers and checks the pinned hashes.
- A public repository makes the findings public. Sending the DGI its own copy of the findings (with the method) stays
  on your call; the plan suggests doing it at, or just before, the first public push.

## 9. Risks

| Risk | Mitigation |
|---|---|
| A CNPS decree after 2016 changed the rates | P1 starts with the decree; check the CNPS's current published rates |
| The note or schedule has legal force the statute reading misses | the practitioner's first question; until then report "the three disagree", not "the note is wrong" |
| The schedule above 750 000 reflects a rule we have not found | treat it as a P1 investigation; ask the DGI if it stays unexplained |
| Encoders fix errors while encoding | the "encode literally" rule; D4's mechanical comparison does not depend on encoders |
| PDF extraction errors (two columns, garbled blocks) | anchor every quote; verify each by a second extraction; the hashes pin the files |
| A publisher replaces a PDF | `tools/fetch.py` fails on the hash; re-anchor before reuse |
| Overlap with Lexifina | credit and cross-check their CC0 model; our additions are the bilingual check, proofs over all salaries, and the three-way reconciliation |

## 10. Decisions (10 Dec 2026)

1. **Scope**: payroll pilot first. D4 (whole-CGI French/English figure comparison) waits.
2. **Practitioner**: none yet. Finding one is part of the work, needed before P6.
3. **Disclosure and publication**: on your go. Given (10 Dec 2026): the project goes public.
4. **Visibility**: public, open source (CC0 1.0). Changed 10 Dec 2026 from "private for now".
5. **Toolchain**: Lean installed (elan 4.5.0, Lean 4.35.0).

## 11. Next actions

Done 10 Dec:
- RAV and CFC located in both editions;
- the schedule above 750 000 explained;
- Lean installed and P0 done;
- first proofs (research note §9).

1. ~~CNPS decree~~: **obtained** (cnps.cm; art. 3 = 4,2 % employee, art. 4 = 750 000 a month). Optional: the ISSA
   profile (issa.int, browser only), to see what its "2020 revision" refers to.
2. ~~D3, complete~~: **done** without a generic `Piecewise.lean`: `tools/gen_zones.py` generates the band lemmas and
   the zone proofs (`LeanLaw/Cm/Zones.lean`). A reusable `Core/Piecewise.lean` waits until a second domain needs one.
3. ~~D2, row by row~~: **done.** All 12 235 rows parsed by position. IRPP is within 0,54 F of the fitted method on
   every row; CRTV matches the ordinance; CCF ignores the round-down-to-the-thousand rule (+1 to 8 F). The "~57 F
   residual" was a text-extraction artifact.
4. ~~Encodings with anchors (P4)~~: **done** (research note §11). French and English agree on all eight provisions
   printed in both.
5. **Practitioner:** a one-page brief, FR/EN, is in `docs/practitioner-brief.md`. Send it to a candidate
   *expert-comptable* or *conseil fiscal* once you pick one.
6. **Publish:** create the public repository, after one last read of the findings. Decide whether the DGI hears first
   (§8).
