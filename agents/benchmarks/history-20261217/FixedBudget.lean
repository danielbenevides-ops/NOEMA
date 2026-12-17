import Std
def probes (a b : Nat) := if a = b then [a] else [a,b]
theorem probeBudget (a b : Nat) : (probes a b).length ≤ 2 := by
  unfold probes
  split <;> simp
