import Std
def grow (n : Nat) (trigger : Bool) := if trigger then min 16 (n+1) else n
theorem bounded (n : Nat) (h : n ≤ 16) (trigger : Bool) : grow n trigger ≤ 16 := by
  cases trigger <;> simp [grow] <;> omega
