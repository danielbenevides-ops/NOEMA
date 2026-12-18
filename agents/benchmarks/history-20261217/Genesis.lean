import Lean
theorem genesisIdentity (x y : Nat) :
 (x+1)*(y+1) = x*y+x+y+1 := by
 rw [Nat.add_mul, Nat.mul_add, Nat.one_mul, Nat.mul_one]
 omega
#print axioms genesisIdentity
