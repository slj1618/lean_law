# lean_law

Machine-checked reading of tax law, starting with **Cameroonian payroll (2026)**. Each rule that decides an employee's
take-home pay is encoded from the official texts, the French and the English editions of the *Code Général des
Impôts*, the CNPS decree, and the DGI's own withholding note and schedule, and [Lean 4](https://lean-lang.org) proves
statements about it **for every salary**, not for samples.

What it has found so far (details, page anchors and caveats in [research/](research/)):

- The DGI's published IRPP withholding schedule follows the statute up to 750 000 F a month. Above that it caps the
  CNPS deduction at 75 000 F instead of 31 500 F and ignores the 4 800 000 F cap on professional expenses, so it
  withholds less than the statute: 85 225 F a month less at 2 000 000 (proved: `schedule_gap_formula`).
- The withholding formula printed in the 2026 CGI for payroll programmers still uses the CNPS figures of a decree
  repealed in 2016 (2,8 % up to 300 000). It over-withholds by up to 8 023 F a month (`note_excess_le`).
- Flat-amount bands (radio levy, local development tax) create 16 salary ranges where a raise lowers take-home pay.
  The widest runs from 500 001 to 502 020 F a month, and the deepest costs 1 549 F a month. Lean proves these are the
  only ones (`dead_iff`). Everywhere else, a raise never costs 10 F or more (`raise_costs_under_10F`).
- Every rule is encoded separately from the French and from the English edition, with verbatim quotes and page anchors
  (`encodings/`). For payroll the two editions agree; the build proves it.
- The French and English editions disagree elsewhere in the code, e.g. on the environmental tax (2 500 vs 2 000 F a
  tonne of cement, 15 F vs "15 thousand" F per package).

**Not legal or tax advice.** Encodings can be wrong. Each one is tied to a quoted, page-anchored source so it can be
checked, and corrections are welcome (open an issue citing the text). See [PLAN.md](PLAN.md) for scope, method and
status, and [DESIGN.md](DESIGN.md) for the general design, built on the Logic kernel of
[lexifina/lean-us-law](https://github.com/lexifina/lean-us-law) (CC0, vendored in `Logic/`).

## Layout

| Path | What |
|---|---|
| `encodings/cm/payroll/` | each rule as JSON: French and English readings, verbatim quotes, PDF pages |
| `LeanLaw/Cm/Payroll.lean` | payroll functions (statute, DGI note, DGI schedule's method) and theorems over every salary |
| `LeanLaw/Cm/Encoded.lean` | generated from `encodings/`: French = English, and Payroll.lean uses the encoded rules |
| `LeanLaw/Cm/Zones.lean` | generated: the complete list of dead zones in take-home pay, proved |
| `Logic/Kernel/` | vendored kernel, byte-identical to upstream (`Logic/NOTICE.md`, `Logic/KERNEL.sha256`) |
| `Tests/` | `Axioms.lean` (no `sorry`, no `native_decide`), `Diff.lean` (values for the differential check) |
| `sources/manifest.json` | official sources pinned by SHA-256 (the PDFs themselves are not redistributed) |
| `research/` | dated findings, each with sources and page anchors |
| `data/` | the DGI schedule as CSV (`bareme-irpp-dssi.csv`, 12 235 rows, parsed by word position) |
| `docs/` | `practitioner-brief.md`: one page, FR/EN, for a reviewing tax practitioner |
| `tools/` | `fetch.py` (download + verify sources), `check_anchors.py` (encodings vs PDFs), `gen_lean.py` + `gen_zones.py` (generate Lean), `audit.py` (axioms), `payroll_ref.py` (exact Python mirror), `diff_check.py`, `bareme_parse.py` + `bareme_check.py` (schedule, row by row), `ctx.py` |

## Build and check

Needs [elan](https://github.com/leanprover/elan) (installs Lean 4.35.0 from `lean-toolchain`), Python 3 with PyMuPDF,
and `pdftotext` (poppler).

```
lake build                                                   # kernel + all proofs
python -I tools/audit.py                                     # every theorem: standard axioms only
python -I tools/diff_check.py                                # Lean definitions = Python reference
python -I tools/gen_lean.py --check                          # Encoded.lean matches encodings/
python -I tools/gen_zones.py --check                         # Zones.lean matches the reference
python -I tools/fetch.py sources/manifest.json sources/raw   # download sources, verify hashes
python -I tools/check_anchors.py                             # every quote and number is on its page
(cd Logic/Kernel && sha256sum -c ../KERNEL.sha256)           # vendored kernel unchanged
python -I tools/bareme_check.py data/bareme-irpp-dssi.csv    # DGI schedule vs statute, every row
```

## Licence

CC0 1.0 Universal (`LICENSE`): public domain dedication. The vendored kernel is CC0 too (`Logic/LICENSE-lean-us-law`).
