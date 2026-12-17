import Std
def adjacent (a b : Fin 6) : Bool := a.val / 2 != b.val / 2
theorem diameterTwo (a b : Fin 6) : a = b ∨ adjacent a b = true ∨ (∃ c : Fin 6, adjacent a c = true ∧ adjacent c b = true) := by
  by_cases h : adjacent a b = true
  · exact Or.inr (Or.inl h)
  · right; right
    let c : Fin 6 := if a.val / 2 = 0 then 2 else 0
    refine ⟨c, ?_, ?_⟩
    all_goals simp [adjacent, c] at *
    all_goals split <;> simp_all <;> omega
