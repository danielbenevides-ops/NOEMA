import Std
theorem factorUnion (a b : Bool) : (a && !b) || (a && b) = a := by
  cases a <;> cases b <;> decide
