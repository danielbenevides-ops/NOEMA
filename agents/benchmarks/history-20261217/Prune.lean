import Std
def resize (n : Nat) (add : Bool) := if add then min 16 (n+1) else n-1
theorem capacity (n : Nat) (h : n ≤ 16) (add : Bool) : resize n add ≤ 16 := by
  cases add <;> simp [resize] <;> omega
