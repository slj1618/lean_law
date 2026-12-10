import Logic.Kernel.Law

/-!
# Logic.Kernel.Refine: a fault found with few features survives every finer description

Each fault is stated over the few features of a case its provisions turn on (is the vessel over 500 GT, has the COTP
permitted it to remain), not over everything true of a real vessel. Is that safe? Here is why it is. Let `C'` be a finer
description of cases (any number of further features) and `f : C' → C` read off the few features from the fine one.
The law over fine cases is the same law read through `f` (`Law.pull`).

* `Contradiction.pull`, `Gap.pull`: a contradiction or gap over the few features is one over the fine cases, provided
  every combination of features is met by some fine case (`g` picks one).
* `Rule.Dead.pull`, `Duty.Impossible.pull`: a dead rule or an impossible duty stays so, with no proviso at all.
* `Law.Consistent.pull`, `Law.Complete.pull`: and soundness carries over the other way: a law consistent (complete)
  over the few features is consistent (complete) over any finer description.

So stating a fault with the fewest features loses nothing: more detail can never make it go away.
-/

namespace Logic

variable {C C' Out : Type}

def Rule.pull (f : C' → C) (r : Rule C Out) : Rule C' Out := ⟨r.cite, fun c => r.covers (f c), fun c => r.yields (f c)⟩

def Law.pull (f : C' → C) (L : Law C Out) : Law C' Out := ⟨L.rules.map (Rule.pull f), L.clash⟩

theorem Law.mem_pull {f : C' → C} {L : Law C Out} {r' : Rule C' Out} (h : r' ∈ (L.pull f).rules) :
    ∃ r ∈ L.rules, r' = r.pull f := by
  simp only [Law.pull, List.mem_map] at h
  obtain ⟨r, hr, rfl⟩ := h
  exact ⟨r, hr, rfl⟩

/-- A contradiction over the few features is one over the fine cases. -/
def Contradiction.pull {L : Law C Out} (f : C' → C) (g : C → C') (hg : ∀ c, f (g c) = c) (x : Contradiction L) :
    Contradiction (L.pull f) where
  case := g x.case
  first := x.first.pull f
  second := x.second.pull f
  first_mem := List.mem_map_of_mem x.first_mem
  second_mem := List.mem_map_of_mem x.second_mem
  first_covers := by show x.first.covers (f (g x.case)); rw [hg]; exact x.first_covers
  second_covers := by show x.second.covers (f (g x.case)); rw [hg]; exact x.second_covers
  clash := by show L.clash (x.first.yields (f (g x.case))) (x.second.yields (f (g x.case))); rw [hg]; exact x.clash

/-- A gap over the few features is one over the fine cases. -/
def Gap.pull {L : Law C Out} {dom : C → Prop} (f : C' → C) (g : C → C') (hg : ∀ c, f (g c) = c) (x : Gap L dom) :
    Gap (L.pull f) (fun c => dom (f c)) where
  case := g x.case
  in_dom := by show dom (f (g x.case)); rw [hg]; exact x.in_dom
  uncovered := by
    intro r' hr' hc
    obtain ⟨r, hr, rfl⟩ := Law.mem_pull hr'
    have : r.covers (f (g x.case)) := hc
    rw [hg] at this
    exact x.uncovered r hr this

theorem Rule.Dead.pull {r : Rule C Out} (f : C' → C) (h : r.Dead) : (r.pull f).Dead := fun c => h (f c)

def Duty.pull (f : C' → C) (d : Duty C) : Duty C' := ⟨d.cite, fun c => d.applies (f c), fun c => d.met (f c)⟩

theorem Duty.Impossible.pull {d : Duty C} (f : C' → C) (h : d.Impossible) : (d.pull f).Impossible :=
  fun c ha hm => h (f c) ha hm

/-- Consistency over the few features carries over to every finer description. -/
theorem Law.Consistent.pull {L : Law C Out} (f : C' → C) (h : L.Consistent) : (L.pull f).Consistent := by
  intro c o₁ o₂ ⟨r₁', m₁, c₁, y₁⟩ ⟨r₂', m₂, c₂, y₂⟩ hcl
  obtain ⟨r₁, h₁, rfl⟩ := Law.mem_pull m₁
  obtain ⟨r₂, h₂, rfl⟩ := Law.mem_pull m₂
  exact h (f c) o₁ o₂ ⟨r₁, h₁, c₁, y₁⟩ ⟨r₂, h₂, c₂, y₂⟩ hcl

/-- Completeness too. -/
theorem Law.Complete.pull {L : Law C Out} {dom : C → Prop} (f : C' → C) (h : L.Complete dom) :
    (L.pull f).Complete fun c => dom (f c) := by
  intro c hd
  obtain ⟨o, r, hr, hc, y⟩ := h (f c) hd
  exact ⟨o, r.pull f, List.mem_map_of_mem hr, hc, y⟩

end Logic
