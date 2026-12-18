import Std
def cost (err k penalty : Nat) := err + k*penalty
theorem complexityMonotone (e a b p : Nat) (h : a ≤ b) : cost e a p ≤ cost e b p := by
  unfold cost
  exact Nat.add_le_add_left (Nat.mul_le_mul_right p h) e
