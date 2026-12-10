import Logic.Kernel.Resolution

/-!
# Logic.Kernel.Amend: what an amendment can and cannot do

Two facts every drafter relies on, proved for any law:

* **Repealing never creates a contradiction; enacting never creates a gap.** Consistency survives removing rules
  (`consistent_of_sub`), completeness survives adding them (`complete_of_super`). So a contradiction can come only from
  what was enacted, and a gap only from what was left out or repealed: the fix for a contradiction is an exception or
  a repeal, for a gap a new rule.
* **An impossible rule leaves its cases unsettled** (`dead_gap`): where a rule that can never apply was the only rule
  meant for a case, that case is a gap. So the two kinds of fault are one failure seen twice: the rule cannot apply, and
  the case it was written for is left without an answer.
* **Redundancy is not unsoundness** (`redundant_consistent`): a rule that only repeats what the law already says adds no
  contradiction.
* **A residual rule closes every gap and opens no contradiction** (`withDefault_consistent`), so a consistent law with
  a residual rule is determinate everywhere (`withDefault_determinate`).
-/

namespace Logic.Law

variable {Case Out : Type}

/-- `L` keeps only rules of `L'` (a repeal), with the same clashes. -/
def Sub (L L' : Law Case Out) : Prop := (∀ r ∈ L.rules, r ∈ L'.rules) ∧ L.clash = L'.clash

/-- Repealing rules cannot create a contradiction. -/
theorem consistent_of_sub {L L' : Law Case Out} (h : Sub L L') (hc : L'.Consistent) : L.Consistent := by
  intro c o₁ o₂ ⟨r₁, m₁, c₁, y₁⟩ ⟨r₂, m₂, c₂, y₂⟩ hcl
  rw [h.2] at hcl
  exact hc c o₁ o₂ ⟨r₁, h.1 r₁ m₁, c₁, y₁⟩ ⟨r₂, h.1 r₂ m₂, c₂, y₂⟩ hcl

/-- Enacting rules cannot create a gap. -/
theorem complete_of_super {L L' : Law Case Out} (h : Sub L L') {dom : Case → Prop} (hc : L.Complete dom) :
    L'.Complete dom := by
  intro c hd
  obtain ⟨o, r, m, cv, y⟩ := hc c hd
  exact ⟨o, r, h.1 r m, cv, y⟩

/-- So a contradiction survives every enactment, and a gap every repeal. -/
def contradiction_persists {L L' : Law Case Out} (h : Sub L L') (x : Contradiction L) : Contradiction L' :=
  ⟨x.case, x.first, x.second, h.1 _ x.first_mem, h.1 _ x.second_mem, x.first_covers, x.second_covers, h.2 ▸ x.clash⟩

def gap_persists {L L' : Law Case Out} (h : Sub L L') {dom : Case → Prop} (x : Gap L' dom) : Gap L dom :=
  ⟨x.case, x.in_dom, fun r m => x.uncovered r (h.1 r m)⟩

/-- Where a dead rule is the only rule that could cover a case of the domain, the case is a gap. -/
def dead_gap (L : Law Case Out) (dom : Case → Prop) (r : Rule Case Out) (hr : r.Dead) (c : Case) (hd : dom c)
    (only : ∀ r' ∈ L.rules, r'.covers c → r' = r) : Gap L dom :=
  ⟨c, hd, fun r' m cov => hr c (only r' m cov ▸ cov)⟩

/-- **Redundancy is not unsoundness.** Adding a rule that, wherever it applies, only repeats what a rule already in force
says keeps a consistent law consistent. So a duplicated provision, an exception that excepts nothing new, or a limit looser
than one already binding is untidy drafting, not a logic fault. -/
theorem redundant_consistent (L : Law Case Out) (r : Rule Case Out) (irrefl : ∀ o, ¬ L.clash o o) (hc : L.Consistent)
    (repeats : ∀ c, r.covers c → ∃ r₀ ∈ L.rules, r₀.covers c ∧ r₀.yields c = r.yields c) :
    (⟨r :: L.rules, L.clash⟩ : Law Case Out).Consistent := by
  have lift : ∀ c o, (⟨r :: L.rules, L.clash⟩ : Law Case Out).Yields c o → L.Yields c o := by
    intro c o ⟨r', m, cv, y⟩
    rcases List.mem_cons.1 m with rfl | m
    · obtain ⟨r₀, m₀, c₀, y₀⟩ := repeats c cv
      exact ⟨r₀, m₀, c₀, y₀.trans y⟩
    · exact ⟨r', m, cv, y⟩
  intro c o₁ o₂ h₁ h₂ hcl
  exact hc c o₁ o₂ (lift c o₁ h₁) (lift c o₂ h₂) hcl

/-- A residual rule opens no contradiction in a consistent law (outcomes never clash with themselves). -/
theorem withDefault_consistent (L : Law Case Out) (d : Out) (irrefl : ∀ o, ¬ L.clash o o) (hc : L.Consistent) :
    (L.withDefault d).Consistent := by
  intro c o₁ o₂ ⟨r₁, m₁, c₁, y₁⟩ ⟨r₂, m₂, c₂, y₂⟩ hcl
  simp only [withDefault, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at m₁ m₂
  rcases m₁ with m₁ | rfl <;> rcases m₂ with m₂ | rfl
  · exact hc c o₁ o₂ ⟨r₁, m₁, c₁, y₁⟩ ⟨r₂, m₂, c₂, y₂⟩ hcl
  · exact c₂ r₁ m₁ c₁
  · exact c₁ r₂ m₂ c₂
  · subst y₁; subst y₂; exact irrefl _ hcl

/-- A consistent law with a residual rule settles every case with one answer. -/
theorem withDefault_determinate (L : Law Case Out) (d : Out) (irrefl : ∀ o, ¬ L.clash o o) (hc : L.Consistent)
    (dom : Case → Prop) : (L.withDefault d).Determinate dom :=
  determinate_of _ dom (withDefault_complete L d dom) (withDefault_consistent L d irrefl hc)

end Logic.Law
