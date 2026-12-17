import Lean
theorem mergeExact (a b x : Int) : a*x+b*x=(a+b)*x := by
  exact (Int.add_mul a b x).symm
theorem factorExact (a b c x y : Int) :
    a*(b*x+c*y) = (a*b)*x+(a*c)*y := by
  rw [Int.mul_add, Int.mul_assoc, Int.mul_assoc]
#print axioms mergeExact
#print axioms factorExact
