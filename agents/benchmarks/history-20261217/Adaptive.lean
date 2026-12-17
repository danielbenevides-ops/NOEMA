import Std
theorem decayBound (w d : Nat) (h : w ≤ 128) (hd : d ≤ 15) :
    w*d/16 + 8 ≤ 128 := by
  have hh : w*d ≤ 128*15 := Nat.mul_le_mul h hd
  omega
