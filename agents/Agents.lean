import Lean

theorem certifiedOptimal (g o u : Nat) (hgo : g ≤ o) (hou : o ≤ u) (hgu : g = u) : g = o := by
  apply Nat.le_antisymm hgo
  simpa [hgu] using hou

#print axioms certifiedOptimal
