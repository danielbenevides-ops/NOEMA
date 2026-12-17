import Lean

namespace Ascension

-- Counts pooled over the two equal-length validation sequences.
def admissible (base cand n : Nat) : Prop :=
  100 * base ≤ 100 * cand + n

theorem short1021 (base cand : Nat) :
    admissible base cand 2042 ↔ base ≤ cand + 20 := by
  unfold admissible
  omega

theorem short1019 (base cand : Nat) :
    admissible base cand 2038 ↔ base ≤ cand + 20 := by
  unfold admissible
  omega

-- A rejected proposal leaves the baseline count unchanged.
theorem fallback (base cand n : Nat) :
    admissible base (if 100 * base ≤ 100 * cand + n then cand else base) n := by
  unfold admissible
  split <;> omega

#print axioms short1021
#print axioms short1019
#print axioms fallback
end Ascension
