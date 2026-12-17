import Std
namespace Neon

def trunc4 (x : Int) := if x < 0 then -((-x) / 4) else x / 4
def shift4 (x : Int) := (x + if x < 0 then 3 else 0) / 4

theorem decay_exact (w : Int) : shift4 (3*w) = trunc4 (3*w) := by
  unfold shift4 trunc4
  split <;> omega

theorem signed_safe (w : Int) (h : -16 ≤ w ∧ w ≤ 16) :
    -128 ≤ 3*w ∧ 3*w+3 ≤ 127 ∧ -16 ≤ shift4 (3*w) ∧ shift4 (3*w) ≤ 16 := by
  unfold shift4
  split <;> omega

theorem window_safe (w d old : Int) (h : -112 ≤ w ∧ w ≤ 112)
    (hd : -1 ≤ d ∧ d ≤ 1) (ho : -1 ≤ old ∧ old ≤ 1) :
    -128 ≤ w+d ∧ w+d ≤ 127 ∧ -128 ≤ w+d-old ∧ w+d-old ≤ 127 := by
  omega

def leak (z : Int) := z - z / 4

theorem cycle_bound (w delta : Int) (hw : -27 ≤ w ∧ w ≤ 27)
    (hd : -8 ≤ delta ∧ delta ≤ 8) :
    -27 ≤ leak (w+delta) ∧ leak (w+delta) ≤ 27 := by
  unfold leak
  omega

theorem inhibition_safe (w peak : Int) (hw : -35 ≤ w ∧ w ≤ 35)
    (hp : -35 ≤ peak ∧ peak ≤ 35) :
    -128 ≤ w - peak / 2 ∧ w - peak / 2 ≤ 127 ∧
    -128 ≤ w - peak / 4 ∧ w - peak / 4 ≤ 127 := by
  omega

#print axioms decay_exact
#print axioms signed_safe
#print axioms window_safe
#print axioms cycle_bound
#print axioms inhibition_safe
end Neon
