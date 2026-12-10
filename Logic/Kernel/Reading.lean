import Logic.Kernel.Sound
import Logic.Kernel.Resolution

/-!
# Logic.Kernel.Reading: drafting faults and genuine faults

A text admits more than one reading: the literal one, and others a court would accept (the special rule read as an
exception, an obvious slip corrected, a word given its defined sense). Whether the law is at fault depends on which
readings are admissible. Three grades, and every law has exactly one of them:

* **sound**: the literal reading is sound;
* **drafting fault**: the literal reading is faulty, but some admissible reading is sound (the text needs mending, the
  law is not broken: a court can read it right);
* **genuine fault**: no admissible reading is sound (no reading saves it; only an amendment can).

`grade_trichotomy` proves every law falls under one of the three. `genuine_iff` ties the top grade to `Fault`: a fault is
genuine when every admissible reading has a fault. `specialis_drafting` places the commonest contradiction, a special rule
inside a general one with no exception, among the drafting faults: lex specialis reads it consistently.
-/

namespace Logic

/-- The readings of a body of law: the literal one, and which readings are admissible (the literal one always is). -/
structure Readings (Case Out Term Val : Type) where
  literal : Body Case Out Term Val
  admissible : Body Case Out Term Val → Prop
  literal_admissible : admissible literal

namespace Readings

variable {Case Out Term Val : Type} (R : Readings Case Out Term Val) (dom : Case → Prop)

def Drafting : Prop := ¬ R.literal.Sound dom ∧ ∃ B, R.admissible B ∧ B.Sound dom

def Genuine : Prop := ∀ B, R.admissible B → ¬ B.Sound dom

/-- Every body of law is sound, at fault in its drafting, or at fault in substance. -/
theorem grade_trichotomy : R.literal.Sound dom ∨ R.Drafting dom ∨ R.Genuine dom := by
  by_cases h : R.literal.Sound dom
  · exact Or.inl h
  · by_cases g : ∃ B, R.admissible B ∧ B.Sound dom
    · exact Or.inr (Or.inl ⟨h, g⟩)
    · exact Or.inr (Or.inr fun B hB hs => g ⟨B, hB, hs⟩)

/-- The grades exclude each other. -/
theorem genuine_not_drafting : R.Genuine dom → ¬ R.Drafting dom :=
  fun g ⟨_, B, hB, hs⟩ => g B hB hs

theorem sound_not_genuine : R.literal.Sound dom → ¬ R.Genuine dom :=
  fun h g => g _ R.literal_admissible h

/-- A fault is genuine exactly when every admissible reading has a fault. -/
theorem genuine_iff : R.Genuine dom ↔ ∀ B, R.admissible B → Nonempty (Body.Fault B dom) := by
  constructor
  · intro g B hB
    exact Classical.byContradiction fun h => g B hB ((B.sound_iff_no_fault dom).2 h)
  · intro h B hB hs
    obtain ⟨f⟩ := h B hB
    exact f.unsound hs

end Readings

/-- The consistency of a law under a reading by preference: if the literal law has a contradiction but the law read
with a preference that orders every clash is consistent, the contradiction is a drafting fault. -/
theorem specialis_drafting {Case Out : Type} (L : Law Case Out) (prefer : Rule Case Out → Rule Case Out → Prop)
    (irrefl : ∀ o, ¬ L.clash o o)
    (ordered : ∀ c, ∀ r₁ ∈ L.rules, ∀ r₂ ∈ L.rules, r₁.covers c → r₂.covers c →
      L.clash (r₁.yields c) (r₂.yields c) → prefer r₁ r₂ ∨ prefer r₂ r₁)
    (x : Contradiction L) :
    ¬ L.Consistent ∧ (L.prevailing prefer).Consistent :=
  ⟨x.inconsistent, L.prevailing_consistent prefer irrefl ordered⟩

end Logic
