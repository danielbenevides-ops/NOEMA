import Std.Tactic.BVDecide
namespace Status
def low (x : BitVec 32) : BitVec 8 := x.truncate 8
theorem projection (x y : BitVec 32) :
    low (x+y) = low x + low y ∧
    low (x-y) = low x - low y ∧
    low (x*y) = low x * low y ∧
    low (x ^^^ y) = (low x ^^^ low y) ∧
    low (x &&& y) = (low x &&& low y) := by
  unfold low
  bv_decide
#print axioms projection
end Status
