import Std
def composeBit (m a b : Bool) := if m then a else b
theorem invariantA (a b c : Bool) : composeBit true a b = composeBit true a c := by rfl
theorem invariantB (a b c : Bool) : composeBit false a b = composeBit false c b := by rfl
