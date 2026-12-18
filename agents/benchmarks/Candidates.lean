import Lean
theorem dotDelta (rest w old new : Int) :
    rest + w * old + w * (new - old) = rest + w * new := by
  rw [Int.mul_sub]
  omega
theorem countDelta (rest : Int) (old new : Bool) :
    rest + (if old then 1 else 0) +
      ((if new then 1 else 0) - (if old then 1 else 0)) =
    rest + (if new then 1 else 0) := by
  cases old <;> cases new <;> simp <;> omega
theorem squaredDelta (rest old new : Int) :
    rest + old * old + (new * new - old * old) = rest + new * new := by omega
theorem thresholdStable (x d t b : Int) (h : x + b < t) (hd : d ≤ b) :
    x + d < t := by omega
theorem polynomialStep (a b x : Int) :
    a * x + b + a = a * (x + 1) + b := by
  rw [Int.mul_add]
  simp
  omega
#print axioms dotDelta
#print axioms countDelta
#print axioms squaredDelta
#print axioms thresholdStable
#print axioms polynomialStep