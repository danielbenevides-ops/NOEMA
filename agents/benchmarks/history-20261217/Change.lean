import Std
def errUpdate (e : Nat) (ok : Bool) := if ok then e-3 else min 24 (e+6)
theorem errBound (e : Nat) (h : e ≤ 24) (ok : Bool) : errUpdate e ok ≤ 24 := by
  cases ok <;> simp [errUpdate] <;> omega
