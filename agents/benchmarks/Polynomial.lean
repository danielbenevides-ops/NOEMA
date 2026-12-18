import Lean
theorem quadraticStep (a b c x : Int) :
    a * (x+1) * (x+1) + b*(x+1)+c =
    a*x*x+b*x+c + (2*a*x+a+b) := by
  simp only [Int.mul_add, Int.add_mul, Int.mul_one]
  rw [show 2*a = a+a by omega]
  rw [Int.add_mul]
  omega
theorem differenceStep (a b x : Int) :
    2*a*(x+1)+a+b = (2*a*x+a+b)+2*a := by
  rw [Int.mul_add, Int.mul_one]
  omega
#print axioms quadraticStep
#print axioms differenceStep
