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
end NoemaStatus
