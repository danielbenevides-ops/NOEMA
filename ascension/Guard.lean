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

-- Short recall at lags 3 and 5, then XOR at lag 3.
theorem jointGuard (b3 b5 bx c3 c5 cx : Nat) :
    (admissible b3 c3 2042 ∧ admissible b5 c5 2038 ∧ admissible bx cx 2042) ↔
    (b3 ≤ c3 + 20 ∧ b5 ≤ c5 + 20 ∧ bx ≤ cx + 20) := by
  rw [short1021, short1019, short1021]

#print axioms short1021
#print axioms short1019
#print axioms fallback
#print axioms jointGuard
end Ascension
