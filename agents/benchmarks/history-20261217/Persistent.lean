import Std
namespace Persistent
def fire (s t : Int) : Bool := decide (t <= s)
theorem stableOn (s t d b : Int) (h : -b <= d) (m : t+b <= s) (hb : 0 <= b) :
    fire (s+d) t = fire s t := by
  have a : t <= s+d := by omega
  have c : t <= s := by omega
  simp [fire,a,c]
theorem stableOff (s t d b : Int) (h : d <= b) (m : s+b < t) (hb : 0 <= b) :
    fire (s+d) t = fire s t := by
  have a : Not (t <= s+d) := by omega
  have c : Not (t <= s) := by omega
  simp [fire,a,c]
#print axioms stableOn
#print axioms stableOff
end Persistent
