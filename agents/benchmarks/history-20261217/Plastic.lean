import Std
def edgeUpdate (w x : Int) := max (-16) (min 16 (w+x))
theorem edgeBound (w x : Int) : -16 ≤ edgeUpdate w x ∧ edgeUpdate w x ≤ 16 := by
  simp [edgeUpdate]
  omega
