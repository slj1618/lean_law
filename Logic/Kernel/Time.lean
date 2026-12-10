import Logic.Kernel.Resolution

/-!
# Logic.Kernel.Time: law in force at a date

Rules come into force and are repealed. A fault is a fault of the law *at a date*: two rules clash only if both are in
force then. `Versioned` attaches to a rule the day it takes effect and, if it has been repealed, the day it stops;
`VLaw.onDay d` is the law in force on day `d`, an ordinary `Law`, so every fault and theorem of the kernel applies to it.

* `onDay_mem`: a rule of the law at `d` is a version in force at `d`.
* `posterior_consistent`: read with *lex posterior* (the later rule prevails), the law at any date is consistent as long
  as no two rules taking effect the same day clash.
* `past_when_written`: a rule made on day `e` for events before day `t ≤ e`, in a law that governs only events from
  its making on, can never apply.
-/

namespace Logic

/-- A rule with the day it takes effect and, if repealed, the first day it no longer applies. -/
structure Versioned (Case Out : Type) where
  rule : Rule Case Out
  since : Nat
  ends : Option Nat := none

/-- In force on day `d`. -/
def Versioned.inForce {Case Out : Type} (v : Versioned Case Out) (d : Nat) : Bool :=
  decide (v.since ≤ d) && match v.ends with
    | none => true
    | some e => decide (d < e)

/-- A body of law over time. -/
structure VLaw (Case Out : Type) where
  versions : List (Versioned Case Out)
  clash : Out → Out → Prop

namespace VLaw

variable {Case Out : Type}

/-- The law in force on day `d`. -/
def onDay (L : VLaw Case Out) (d : Nat) : Law Case Out where
  rules := (L.versions.filter fun v => v.inForce d).map (·.rule)
  clash := L.clash

theorem onDay_mem (L : VLaw Case Out) (d : Nat) (r : Rule Case Out) (h : r ∈ (L.onDay d).rules) :
    ∃ v ∈ L.versions, v.inForce d = true ∧ v.rule = r := by
  simp only [onDay, List.mem_map, List.mem_filter] at h
  obtain ⟨v, ⟨hv, hf⟩, rfl⟩ := h
  exact ⟨v, hv, hf, rfl⟩

/-- *Lex posterior* at a date: if `since` tells apart any two rules in force that clash in a case both cover, the law at
that date, read with the later rule prevailing, is consistent. -/
theorem posterior_consistent (L : VLaw Case Out) (d : Nat) (since : Rule Case Out → Nat) (irrefl : ∀ o, ¬ L.clash o o)
    (distinct : ∀ c, ∀ r₁ ∈ (L.onDay d).rules, ∀ r₂ ∈ (L.onDay d).rules, r₁.covers c → r₂.covers c →
      L.clash (r₁.yields c) (r₂.yields c) → since r₁ ≠ since r₂) :
    ((L.onDay d).prevailing fun r₁ r₂ => since r₂ < since r₁).Consistent :=
  (L.onDay d).prevailing_by_rank_consistent since irrefl distinct

end VLaw

/-- **Past when written.** A rule made on day `e` covers only events dated before `t`, with `t ≤ e`; the law governs
only events from its making on. Then the rule never applies. -/
theorem past_when_written {Case Out : Type} (time : Case → Nat) (e t : Nat) (hte : t ≤ e) (r : Rule Case Out)
    (before : ∀ c, r.covers c → time c < t) :
    Rule.Dead { r with covers := fun c => r.covers c ∧ e ≤ time c } :=
  fun c ⟨hc, he⟩ => by have := before c hc; omega

end Logic
