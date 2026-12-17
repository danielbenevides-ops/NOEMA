import Std
theorem scoreBound (s : Nat) (h : s ≤ 64) (r : Bool) :
    s*7/8 + (if r then 8 else 0) ≤ 64 := by
  cases r <;> simp <;> omega
