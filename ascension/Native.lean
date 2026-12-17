import Lean

namespace Ascension

-- Column projection of a vertical stack equals the two separate projections.
theorem stackedRows {R O : Type} (gate up : List R) (dot : R → O) :
    (gate ++ up).map dot = gate.map dot ++ up.map dot := by
  exact List.map_append dot gate up

def route (n : Nat) (ready repeated : Bool) : Nat :=
  if n = 1 then 0
  else if ready && (n == 2 || n == 16) && !repeated then 2 else 1

theorem noColdGraph (n : Nat) (repeated : Bool) :
    route n false repeated ≠ 2 := by
  unfold route
  split <;> simp

theorem dispatchCorrect {O : Type} (single rows batch : O)
    (n : Nat) (ready repeated : Bool)
    (hr : rows = single) (hb : ready = true → batch = single) :
    (if route n ready repeated = 0 then single
     else if route n ready repeated = 2 then batch else rows) = single := by
  cases ready
  · simp [noColdGraph, hr]
  · simp [hb rfl, hr]

#print axioms stackedRows
#print axioms noColdGraph
#print axioms dispatchCorrect
end Ascension
