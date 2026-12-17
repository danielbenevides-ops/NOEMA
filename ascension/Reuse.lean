import Lean

namespace Ascension
-- Gate and up are fixed deterministic operators on the packed input.
theorem reusePair {P O : Type} (gate up : P → O) (a b : P) (h : a = b) :
    (gate a, up a) = (gate b, up b) := by
  rw [h]

-- Repeated adjacent hits reuse the most recent computed value.
theorem adjacentCache {P O : Type} [DecidableEq P] (f : P → O)
    (previous current : P) (cached : O) (valid : cached = f previous) :
    (if current = previous then cached else f current) = f current := by
  split
  · rename_i h
    rw [h, valid]
  · rfl

#print axioms reusePair
#print axioms adjacentCache
end Ascension
