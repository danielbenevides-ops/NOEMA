import Std
theorem maskedLinear (a b m : Bool) : (xor a b && m) = xor (a && m) (b && m) := by
 cases a <;> cases b <;> cases m <;> decide
