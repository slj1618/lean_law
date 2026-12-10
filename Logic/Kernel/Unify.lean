import Logic.Kernel.Sound
import Logic.Kernel.Amend

/-!
# Logic.Kernel.Unify: two ways to fail, too many answers or too few

A sound law gives, in every case it must settle, exactly one answer that can be followed, and each term exactly one
meaning. Every logic fault is a failure of "exactly one", in one of two directions:

* **too many**: a contradiction (two clashing answers), conflicting definitions (two classifications of one thing,
  `DefinitionConflict.contradiction`), an inverted rule (the words give one answer, the law's own statement of purpose
  another: `Inverted.asContradiction`), a circular definition that leaves a meaning open (two meanings fit);
* **too few**: a gap (no answer), an impossible rule (a rule no case meets leaves its cases with no answer: `dead_gap`; a
  duty no conduct meets leaves no lawful course), a paradox (no meaning fits).

`Fault.direction` sorts each fault of a body of law into one of the two, and `Inverted.asContradiction` shows the inverted
rule is a contradiction with the law's purpose made into a rule: the six kinds come down to two failures of one property.
-/

namespace Logic

/-- The two directions in which "exactly one" fails. -/
inductive Direction where
  | tooMany
  | tooFew
  deriving DecidableEq, Repr

/-- Each fault of a body of law fails "exactly one" in one direction. -/
def Body.Fault.direction {Case Out Term Val : Type} {B : Body Case Out Term Val} {dom : Case → Prop} :
    Body.Fault B dom → Direction
  | .contradiction _ => .tooMany
  | .gap _ => .tooFew
  | .dead _ _ _ => .tooFew
  | .unmeetable _ _ _ => .tooFew
  | .circular _ => .tooMany
  | .paradox _ => .tooFew
  | .inverted _ _ _ => .tooMany

/-- The law's statement of purpose, made into a rule: in the cases the rule covers, the intended outcome. -/
def intentRule {Case Out : Type} (r : Rule Case Out) (intended : Case → Out) : Rule Case Out :=
  ⟨"stated intent", r.covers, intended⟩

/-- **An inverted rule is a contradiction with the law's own purpose.** Put the rule beside its stated intent, read as a
rule over the same cases: where the words and the intent part, the two clash. -/
def Inverted.asContradiction {Case Out : Type} {r : Rule Case Out} {intended : Case → Out}
    (x : Inverted r fun c o => o = intended c) :
    Contradiction (⟨[r, intentRule r intended], fun a b => a ≠ b⟩ : Law Case Out) where
  case := x.case
  first := r
  second := intentRule r intended
  first_mem := List.Mem.head _
  second_mem := List.Mem.tail _ (List.Mem.head _)
  first_covers := x.covers
  second_covers := x.covers
  clash := x.breaks

/-- And conversely: where the rule and its stated intent clash, the rule is inverted. -/
def Inverted.ofContradiction {Case Out : Type} {r : Rule Case Out} {intended : Case → Out} (c : Case)
    (hc : r.covers c) (h : r.yields c ≠ intended c) : Inverted r fun c o => o = intended c :=
  ⟨c, hc, h⟩

end Logic
