import Std
def dist (a b : Bool) : Nat := if a == b then 0 else 1
theorem bitTriangle : ∀ a b c : Bool, dist a c ≤ dist a b + dist b c := by decide
