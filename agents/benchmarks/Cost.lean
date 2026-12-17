import Lean
def fullCost (n updates : Nat) := n * updates
def deltaCost (n updates : Nat) := n + 3 * updates
theorem amortized5000 (n updates : Nat)
    (hn : 30000 ≤ n) (hu : 10000 ≤ updates) :
    5000 * deltaCost n updates ≤ fullCost n updates := by
  unfold deltaCost fullCost
  have h1 : 5000 * n ≤ n * (updates / 2) := by
    rw [Nat.mul_comm 5000 n]
    exact Nat.mul_le_mul_left n (by omega)
  have h2 : 15000 * updates ≤ n * (updates - updates / 2) := by
    calc
      15000 * updates ≤ 30000 * (updates - updates / 2) := by omega
      _ ≤ n * (updates - updates / 2) := Nat.mul_le_mul_right _ hn
  have h3 : n * (updates / 2) + n * (updates - updates / 2) = n * updates := by
    rw [← Nat.mul_add]
    congr 1
    omega
  omega
#print axioms amortized5000
