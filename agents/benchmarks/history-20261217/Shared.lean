import Std
def update (s x : Int) := max (-5) (min 5 (s+x))
theorem bounded (s x : Int) : -5 ≤ update s x ∧ update s x ≤ 5 := by
  simp [update]
  omega
