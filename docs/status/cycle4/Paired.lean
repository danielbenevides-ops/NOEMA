import Lean

namespace NoemaStatus

-- Counts refer to the same paired binary trials in both policies.
theorem pairedBalance (both learnedOnly fixedOnly : Nat) :
    (both + learnedOnly) + fixedOnly = (both + fixedOnly) + learnedOnly := by
  omega

theorem oneLoss (both learnedOnly fixedOnly : Nat)
    (hw : learnedOnly = 0) (hl : fixedOnly = 1) :
    (both + learnedOnly) + 1 = both + fixedOnly := by
  omega

#print axioms pairedBalance
#print axioms oneLoss
-- Initial genomes are excluded. Each complete generation scores 112 offspring.
theorem generationCount (generations : Nat)
    (h : 112 * generations = 4144 + 17248 + 8512 + 13664 + 15344) :
    generations = 526 := by
  omega

#print axioms generationCount
end NoemaStatus
