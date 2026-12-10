# lean_law: design sketch

Draft, 10 Dec 2026. The Lean below is signatures and statements only; it has not been compiled (no Lean toolchain on
this machine yet). Proofs marked `sorry` are obligations, not shortcuts.

## 1. Goal

Find logic faults in a body of law (two rules that cannot both be followed, a case no rule settles, a rule that can
never apply, a duty that can never be met, circular or conflicting definitions) with Lean, such that every reported
fault is:

- **found by the checker** over an encoding of the whole scope, not formalised after a reader claimed it;
- **anchored** to the full verbatim text it rests on, in a dated, hash-pinned official source;
- **traceable**: who or what encoded each rule, and whether an independent second encoding agreed;
- **graded**: whether it survives the priorities the text states ("notwithstanding ...") and the canons
  (specific over general, later over earlier, higher over lower), under every admissible reading.

Starting point: the `Logic/` library of [lexifina/lean-us-law](https://github.com/lexifina/lean-us-law) (CC0, commit
`07d1dc1`). Its kernel is jurisdiction-agnostic and its theorems are sound. The weaknesses of that project lie in how
encodings are made and what an encoder is free to choose; that is where this design differs.

## 2. Take, change, add

### Take (vendor into `LeanLaw/Kernel/`, with a NOTICE pinning the commit)

| File | What it gives |
|---|---|
| `Law.lean` | `Rule`, `Law`, and fault witnesses: `Contradiction`, `Gap`, `Rule.Dead`, `Duty.Impossible`, `Circular`, `Paradox`, `DefinitionConflict`, `Inverted` |
| `Norm.lean`, `Comply.lean` | must / must not / may / need not, `Limit` (floors, ceilings); consistency ↔ compliability for each |
| `Search.lean`, `Measure.lean`, `Grid.lean` | finite searches over cases and threshold grids, each proved to miss nothing |
| `Resolution.lean`, `Reading.lean` | `prevailing` (law read with a preference), lex specialis, rank; sound / drafting / genuine trichotomy over admissible readings |
| `Time.lean`, `Amend.lean`, `Refine.lean` | law in force on a day; repeal cannot create a contradiction; redundancy is not unsoundness; faults survive finer descriptions |

Vendor rather than depend: their repo is ~1 GB and we change how `Law.clash` is supplied.

### Change

| Theirs | Problem | Ours |
|---|---|---|
| `Law.clash` is a free parameter, chosen per fault | The encoder decides what counts as a clash. 426 of their faults prove `noCompliance` under exact-value semantics (`a ≠ b`). That is how 21 CFR 520.441 ("do not slaughter within 5 days" / "within 24 hours") becomes "no conduct complies", although waiting 5 days satisfies both. | One closed `Outcome` type; clash is **derived** from its semantics and proved equal to "no world satisfies both" (§4). Encodings cannot choose it. |
| `Norm` carries no act | A `Law Case Norm` is implicitly about one act | `deontic act norm`; norms clash only on the same act |
| measures are bare `Nat` | "5 days" and "24 hours" compare correctly only if someone converted | every quantity has a unit in the vocabulary; literals are converted at generation and the conversion is recorded |
| one `Case` structure per fault, fields picked after the fault was known (1–2 fields in 83% of the 1,018 fault models parsed) | The model is fitted to the claim; rules in scope that would settle the clash ("except as provided in ...") are left out | one vocabulary per scope, frozen before encoding; every rule in scope is encoded; Lean finds the faults |
| reading-only faults sit beside proved ones (`Evidence.check (.reading q _) = (q != "")`) | "found" and "proved" blur | a reading is a hypothesis for the encoding queue, never a finding |
| a rule's `quote` is a ~5-word prefix | encodings cannot be audited against the text | full verbatim span, with offsets into a pinned source, checked at generation |
| who did the reading is not recorded | | provenance on every encoding (§6) |
| `sound_iff_no_fault` presented as showing the fault list is complete | true by definition of `Sound` | keep it, describe it as the definition it is |

### Add

Typed outcomes (§4), overrides as data (§5), encoding equivalence (§6), scope closure and open references (§7),
smells: shadowed rules and boundary-only overlaps (§8), amendments (§11).

## 3. Architecture

```
official sources ─fetch, pin (sha256)─► structure ─► scope ─► vocabulary (frozen)
                                                         │
                                          encoder A ─────┼───── encoder B     independent, schema-constrained JSON
                                                         ▼
                                         equivalence check (Lean, decided on the grid)
                                              agree │          │ disagree ─► adjudication
                                                    ▼
                                generated Lean: rules + overrides + provenance
                                                    ▼
                                 lake build: search → witnesses → grade
                                                    ▼
                                             findings report
```

```
lean_law/
├─ lakefile.toml, lean-toolchain
├─ LeanLaw/
│  ├─ Kernel/            vendored from lean-us-law Logic/Kernel (CC0); NOTICE pins 07d1dc1
│  ├─ Core/
│  │  ├─ Outcome.lean    typed outcomes, derived clash, consistent ↔ compliable
│  │  ├─ Vocab.lean      acts, quantities (with units), terms, yes/no features, enums
│  │  ├─ Cond.lean       conditions over the vocabulary; compiles to Kernel GCond
│  │  ├─ Prov.lean       source pins, anchors, provenance
│  │  ├─ Override.lean   notwithstanding / except as provided / subject to → preference
│  │  ├─ Scope.lean      coverage, closure, open references
│  │  ├─ Equiv.lean      two encodings agree on every case (grid decision)
│  │  ├─ Smell.lean      shadowed rules, boundary-only overlaps
│  │  └─ Check.lean      search + grading → Finding
│  ├─ Corpus/<jur>/<scope>/     generated; never edited by hand
│  └─ Tests/                    golden cases (§10)
├─ encodings/<jur>/<scope>/<provision>.json   source of truth for rules; reviewed in PRs
├─ sources/manifest.json                      url, retrieval date, sha256 per source document
├─ tools/   fetch.py  parse.py  vocab.py  encode.py  adjudicate.py  gen_lean.py  report.py
└─ findings/                                  generated report
```

Rules live as JSON, not hand-written Lean: encoders (people or models) fill a constrained schema that is validated
before Lean sees it, diffs are reviewable, and the Lean is reproducible from it. Hand-written Lean is for the kernel,
`Core/` and tests.

## 4. Typed outcomes

The central change. Every rule yields one `Outcome`; what clashes follows from what each outcome asks of the world.

```lean
import LeanLaw.Kernel.Comply
namespace LeanLaw
open Logic

abbrev ActId  := Nat   -- indices into the scope's vocabulary (Vocab.lean)
abbrev QtyId  := Nat   -- each quantity has one unit; literals are converted to it at generation
abbrev TermId := Nat

/-- Everything a rule can yield. Closed: an encoding picks one of these, never a clash relation. -/
inductive Outcome where
  | deontic  (act : ActId) (n : Norm)   -- must / must not / may / need not do `act`
  | limit    (q : QtyId) (l : Limit)    -- `q` is at least / at most k
  | value    (q : QtyId) (v : Nat)      -- `q` is exactly v
  | classify (t : TermId) (b : Bool)    -- the case is (is not) a `t`
  deriving DecidableEq, Repr

/-- A world: which conduct is lawful for each act, each quantity's value, each term's classification. -/
structure World where
  conduct : ActId → Conduct
  qty     : QtyId → Nat
  term    : TermId → Bool

def Outcome.sat : Outcome → World → Prop
  | .deontic a n,  w => n.sat (w.conduct a)
  | .limit q l,    w => l.sat (w.qty q)
  | .value q v,    w => w.qty q = v
  | .classify t b, w => w.term t = b

def Outcome.semantics : Semantics Outcome World := ⟨Outcome.sat⟩

/-- Derived from `sat`: outcomes about different acts, quantities or terms never clash. -/
def Outcome.clash : Outcome → Outcome → Bool
  | .deontic a m,  .deontic b n  => a == b && decide (Norm.Clash m n)
  | .limit p l,    .limit q m    => p == q && decide (Limit.Clash l m)
  | .value p v,    .value q u    => p == q && v != u
  | .value p v,    .limit q l
  | .limit q l,    .value p v    => p == q && !decide (l.sat v)
  | .classify s b, .classify t c => s == t && b != c
  | _, _ => false

/-- Obligation 1: a clash is exactly the absence of a world that satisfies both. -/
theorem Outcome.clash_iff (a b : Outcome) : a.clash b = true ↔ ¬ ∃ w, a.sat w ∧ b.sat w := sorry

/-- Every generated law is built with this; there is no other way to supply a clash. -/
def mkLaw {Case : Type} (rules : List (Rule Case Outcome)) : Law Case Outcome :=
  ⟨rules, fun a b => a.clash b = true⟩

/-- Obligation 2: pairwise consistency is joint compliability. Per act, the deontic square
(`Norm.consistent_iff_compliable`); per quantity, Helly on the line (values are one-point intervals, extending
`Limit.consistent_iff_compliable`); per term, a boolean; different keys never interact. -/
theorem consistent_iff_compliable {Case : Type} (rules : List (Rule Case Outcome)) :
    (mkLaw rules).Consistent ↔ (mkLaw rules).Compliable Outcome.semantics := sorry
```

Obligation 2 is what makes a search result mean something: a contradiction found always means nobody can comply in
that case, and none found means somebody can.

**Worked example: 21 CFR 520.441(d)(4)(iii)(C)** (one of lean-us-law's featured contradictions). Two readings are
admissible:

- *conduct*: `r1` = sponsors {066104, 069043, 069254, 076475} ∧ hours_since_treatment < 120 ⇒ `deontic slaughter mustNot`;
  `r2` = sponsor 069254 ∧ hours_since_treatment < 24 ⇒ `deontic slaughter mustNot`. No clash. `r2` is shadowed by `r1`
  (every case `r2` covers, `r1` covers with an outcome at least as strict). Their own `Amend.redundant_consistent`
  says this is not a logic fault.
- *label content*: `value withdrawal_period_h 120` and `value withdrawal_period_h 24` for sponsor 069254. Clash.

`Reading.lean` then grades it: literal reading faulty, an admissible reading sound, so a **drafting fault**, not a
genuine one. The report reads: "the table gives sponsor 069254 two withdrawal periods; the stricter one governs
conduct; fix the table". That is accurate. "No conduct complies" is not.

**Not in v1**: outcomes computed from the case ("a fee of 2% of the amount"). Grid search is complete only for constant
outcomes behind threshold conditions (`Grid.lean`). Computed outcomes need linear arithmetic; later, compile them to
Presburger formulas and decide with `omega`. Their `foundCandidates` route covers 67 such faults but is not proved to
miss nothing; we keep it out rather than mixing grades.

## 5. Overrides as data

The first reason lean-us-law lists for rejected contradiction claims is that the text itself orders the two rules.
Here that ordering is encoded, not left to a reader:

```lean
/-- Priority stated in the text, each with the words that state it. -/
inductive Override where
  | notwithstanding  (winner loser : String) (anchor : Anchor)  -- "Notwithstanding <loser>, <winner> ..."
  | exceptAsProvided (winner loser : String) (anchor : Anchor)  -- "Except as provided in <winner>, <loser> ..."
  | subjectTo        (winner loser : String) (anchor : Anchor)  -- "Subject to <winner>, <loser> ..."
```

`winner` and `loser` name provisions; `prefer r₁ r₂` holds when `r₁`'s provision beats `r₂`'s through the transitive
closure of the edges. An edge whose target lies outside the scope becomes an open reference (§7). "In addition to" and
"without regard to" are recorded as non-overrides so that their absence is never confused with being missed.

Checking order: literal search → read with `prevailing` (stated overrides) → canons (specialis via
`Law.MoreSpecific`, decidable on the grid; posterior via `Time.lean`; superior via a source rank: constitution >
statute > regulation > guidance) → grade (§8).

## 6. Encodings, provenance, and a checked second reading

```lean
structure Anchor where
  source : String   -- id in sources/manifest.json (url, retrieval date, sha256)
  start  : Nat      -- byte offsets of the span in that source
  stop   : Nat
  quote  : String   -- the whole span, verbatim; gen_lean.py checks it against the pinned text

structure Prov where
  cite     : String        -- "21 CFR 520.441(d)(4)(iii)(C)"
  anchor   : Anchor
  reading  : String        -- which admissible reading this rule belongs to ("conduct", "label")
  encoders : List String   -- "human:<id>", "model:<model-id>@<prompt-sha256>"
  agreed   : Bool          -- an independent second encoding matched (Equiv.lean)

structure LRule where
  id   : String
  cond : GCond             -- compiled from Cond.lean: enums and units resolved
  out  : Outcome
  prov : Prov
```

The JSON form, one file per provision (abridged):

```json
{
  "provision": "us/cfr/t21/s520.441/d/4/iii/C",
  "anchor": {"source": "ecfr-t21-2026-12-03", "start": 0, "stop": 0, "quote": "For Nos. 066104, ... within 24 hours of treatment."},
  "readings": [
    {"id": "conduct", "rules": [
      {"id": "r1", "quote": "For Nos. 066104, 069043, 069254, and 076475: Do not slaughter animals for food within 5 days of treatment.",
       "when": {"all": [{"in": ["sponsor", [66104, 69043, 69254, 76475]]},
                        {"lt": ["time_since_treatment", {"v": 5, "unit": "day"}]}]},
       "then": {"deontic": {"act": "slaughter_for_food", "norm": "mustNot"}}}
    ]},
    {"id": "label", "rules": ["..."]}
  ],
  "overrides": [],
  "encoder": {"kind": "model", "model": "<model-id>", "prompt_sha256": "<sha>", "run": "A"}
}
```

**Second reading as a decision, not an opinion.** Two encoders work blind to each other and to any fault hypotheses.
Two encodings of a provision agree when, in every case, they yield the same outcomes. With threshold conditions and
constant outcomes this is decidable on the grid of the union of their thresholds (generalising `GCond.agree_iff` from
one condition to rule lists):

```lean
theorem agree_iff (A B : List LRule) (n : Nat) (hs : WellScoped A B n) :
    (∀ x o, (mkLaw (A.map toRule)).Yields x o ↔ (mkLaw (B.map toRule)).Yields x o) ↔ gridAgree A B n = true := sorry
```

On disagreement Lean returns the first differing case in vocabulary terms ("sponsor 069254, 24 h after treatment: A
says must not slaughter, B says nothing"), which is what an adjudicator needs. The agreement rate per scope is
published. Caveat: two runs of one model share its mistakes, so agreement is an upper bound on accuracy. Use encoders
from different model families or people, and report the error rate of a human-reviewed random sample of agreed
encodings.

## 7. Scope, coverage, open references

- A **scope** is a set of provisions (a CFR part, a chapter of a code).
- **Coverage**: every subdivision with words has an entry, either rules or `none` with a reason (heading, lead-in,
  purpose clause). Checked in Lean as in their `Coverage.complete`.
- **Closure**: the definitions of every vocabulary term used, and every provision outside the scope that the scope's
  text points at with override language, are pulled into the scope or listed as **open references**.
- Every finding carries the open references that could touch its rules. None means closed-world. Otherwise the
  finding reads "holds unless <provision> provides otherwise".
- **Vocabulary**: proposed per scope (model or person), approved by a person, frozen before encoding. An encoder who
  cannot express a condition in it raises a vocabulary issue instead of approximating. `Refine.lean` protects only one
  direction: a fault survives a finer vocabulary *if the rules really depend on nothing else*. A missing feature shows
  up as a fault that is not one.
- Vague terms ("reasonable", "promptly") become uninterpreted yes/no features; findings that turn on one are flagged.

## 8. Findings and grades

```lean
inductive Kind  | contradiction | gap | dead | unmeetable | circular | paradox | defConflict | inverted
inductive Grade | genuine | drafting (canon : String) | smell (what : String)
inductive Level | proved2 | proved1 | mechanical   -- see below

structure Finding where
  kind     : Kind
  rules    : List String              -- rule ids, each with its Prov
  witness  : List (String × String)   -- vocabulary name ↦ value with unit: ("weight", "30 lb")
  grade    : Grade
  readings : List String              -- the admissible readings under which it holds
  openRefs : List String
  level    : Level
```

Grades, decided by `Reading.lean` over all admissible readings:

- resolved by a stated override: not reported (kept as info);
- resolved by a canon, or sound under some admissible reading: **drafting** (canon or reading named);
- faulty under every admissible reading, no canon orders it: **genuine**;
- **smells**, not faults: a shadowed rule (covered by a stricter rule, `Amend.redundant_consistent`); a boundary-only
  overlap (the clash set is a single threshold value, e.g. 30 lb in rows "10-30" and "30-50" of 21 CFR 522.2404).

Levels: **proved2** = proved over an agreed (or adjudicated) double encoding with full coverage; **proved1** = proved
over a single encoding; **mechanical** = structure and reference faults (their reference layer can be reused almost as
is). Fault lists from reading, ours or other projects', are inputs to the encoding queue and never appear as findings.
`inverted` is reported only when the intent it is checked against is itself quoted (a purpose clause, a parallel
provision), never inferred.

## 9. Pipeline (tools/)

1. `fetch.py`: download official sources, write `sources/manifest.json` (url, date, sha256).
2. `parse.py`: structure (sections, subdivisions, status) from the official XML.
3. `vocab.py`: propose the scope vocabulary; a person approves; frozen with a hash.
4. `encode.py`: two independent schema-constrained runs per provision; validates ids, units, and that every quote is
   the exact text at its offsets.
5. `gen_lean.py`: JSON → `LeanLaw/Corpus/...`, with `Equiv` checks per provision.
6. `adjudicate.py`: queue of disagreements with their differing case; resolution recorded with its author.
7. `lake build` → `report.py`: findings with witnesses in plain words, grades, open references, provenance.

## 10. Tests

Golden (hand-encoded in `LeanLaw/Tests/`):

1. 21 CFR 520.441: no genuine contradiction; drafting under the label reading; shadowed smell under the conduct reading.
2. 21 CFR 522.2404 dog dosage table: contradiction at 30 lb, boundary-only, not ordered by specificity.
3. A "notwithstanding" pair: resolved, not reported.
4. A control scope proved sound end to end (their `Controls.lean` has repaired shapes to start from).

Mutation: changing a threshold in an encoding must change or remove its finding (guards against vacuous proofs).

Benchmark: for every lean-us-law logic fault inside the pilot scope, do we find it? If not, which mechanism explains
the difference: a stated override, outcome semantics, scope, or an encoding error on either side. That table is the
first result worth publishing.

## 11. Amendments (later)

Typed instructions (strike, insert, strike and insert, redesignate, add at end) applied to structure and encodings,
then a findings diff before and after. `Amend.lean` makes the check incremental: repeal cannot create a contradiction
and enactment cannot create a gap, so only pairs involving new or changed rules need searching for contradictions,
and only removed rules' cases for gaps.

## 12. Pilot and milestones

**Superseded (10 Dec 2026):** the first pilot is Cameroon payroll; see [PLAN.md](PLAN.md). It needs outcomes computed
from an amount, so the "not in v1" item of §4 moves into v1 as `Core/Piecewise.lean`. The US scope below remains a
possible comparison with lean-us-law.

**Earlier pilot scope: 21 CFR Parts 520–529** (new animal drugs: dosage tables, withdrawal periods, sponsor lists). Thresholds
everywhere, so grid-decidable; public domain; two of the examples above sit there, giving a direct comparison.

| | Milestone | Done when |
|---|---|---|
| M0 | Toolchain | elan + Lean 4.35; vendored kernel builds alone; NOTICE written |
| M1 | `Core/Outcome` | both obligations proved; golden tests 1–3 pass |
| M2 | One section end to end | JSON schema, `gen_lean.py`, anchors checked against a pinned source |
| M3 | Pilot encoded | vocabulary frozen, double encoding, `Equiv`, agreement rate reported |
| M4 | Pilot results | findings report; benchmark table against lean-us-law |
| M5 | Amendments | instruction types, incremental re-check, bill diff |

## 13. Risks

- **Encoding fidelity stays the trust bottleneck.** This design makes it visible and measured (anchors, provenance,
  agreement, sampled error rate), not solved.
- **Vocabulary choice is judgment.** Too coarse invents faults, too fine slows the search. Mitigated by freeze-then-flag
  and by reporting which features each finding turns on.
- **Grid size** grows as ∏(thresholds per measure + 1). Keep scopes to clusters of sections that share features; one
  Lean module per scope; `decide +kernel` as they do.
- **Build memory**: theirs needs ~30 GB for the whole corpus. Small scopes keep each module cheap.

## 14. Open questions

1. Target corpus after the pilot: US federal, a state, another country?
2. Purpose: research write-up, a linting tool for drafters, or a product?
3. Encoders: models, people, or both, and which model families?
4. Vendor their kernel (recommended) or depend on lean-us-law as a Lake package?
