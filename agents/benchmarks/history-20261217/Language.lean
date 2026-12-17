import Lean
def deriveY (x : Int) := 3*x+1
def deriveZ (x : Int) := deriveY x+x
def refresh (x : Int) : Int × Int := (deriveY x,deriveZ x)
def update (s : Int × Int) (old new : Int) : Int × Int :=
  if old = new then s else refresh new
theorem updateCorrect (old new : Int) :
    update (refresh old) old new = refresh new := by
  unfold update
  split
  next h => rw [h]
  next => rfl
theorem unaffected (a b new : Int) :
    (refresh new, refresh b).2 = (refresh a, refresh b).2 := by rfl
#print axioms updateCorrect
#print axioms unaffected
