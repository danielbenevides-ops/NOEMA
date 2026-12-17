import Std
namespace Meta
def fire (s t : Int) : Bool := decide (t <= s)
theorem certainFire (s r b t : Int) (h : -b <= r) (c : t <= s-b) :
    fire (s+r) t = true := by
  unfold fire
  have hh : t <= s+r := by omega
  simp [hh]
theorem certainSilent (s r b t : Int) (h : r <= b) (c : s+b < t) :
    fire (s+r) t = false := by
  unfold fire
  have hh : Not (t <= s+r) := by omega
  simp [hh]
#print axioms certainFire
#print axioms certainSilent
end Meta
