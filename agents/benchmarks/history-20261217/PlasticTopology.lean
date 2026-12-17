import Std
def update (w d : Int) := max (-16) (min 16 (w+d))
theorem bounded (w d : Int) : -16 ≤ update w d ∧ update w d ≤ 16 := by
 unfold update
 omega
