import Cache
namespace Status

-- A new slot can be empty or copied from any old slot.
-- Reordering and eviction alone cannot create an invalid score.
theorem relocate {w : Nat} (xs : List (Reg w × (BitVec w → Nat)))
    (old next : Table) (valid : Valid xs old)
    (origin : ∀ i, next i = none ∨ ∃ j, next i = old j) :
    Valid xs next := by
  intro i k v hit
  rcases origin i with empty | ⟨j, eq⟩
  · rw [empty] at hit
    contradiction
  · exact valid j k v (eq.symm.trans hit)

#print axioms relocate
end Status
