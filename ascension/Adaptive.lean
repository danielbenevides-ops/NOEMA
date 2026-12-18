import Lean

namespace Ascension

-- The token condition may miss reuse, but cannot make a false hit.
theorem guardedReuse {P O : Type} [DecidableEq P] (f : P → O)
    (eligible : Bool) (previous current : P) (cached : O)
    (valid : cached = f previous) :
    (if eligible = true ∧ current = previous then cached else f current) = f current := by
  split
  · rename_i h
    rw [h.2, valid]
  · rfl

-- Reindexing independent token and weight-row evaluations.
theorem rowFirst {P W O : Type} (dot : W → P → O) (x : Nat → P)
    (w : Nat → W) (t r : Nat) :
    (fun i j => dot (w i) (x j)) r t =
    (fun j i => dot (w i) (x j)) t r := by
  rfl

#print axioms guardedReuse
#print axioms rowFirst
end Ascension
