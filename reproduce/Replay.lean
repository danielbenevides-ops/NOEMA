import Lean

namespace Replay

-- One generation evaluates indices 16 through 127. Initial scores are separate.
def evaluated (generations : Nat) : Nat := (128 - 16) * generations

theorem validCount (g : Nat) (bound : g ≤ 2000) :
    evaluated g ≤ 224000 ∧ evaluated g % 112 = 0 ∧ evaluated g / 112 = g := by
  unfold evaluated
  omega

theorem recoverGenerations (n : Nat) (bound : n ≤ 224000) (aligned : n % 112 = 0) :
    ∃ g : Nat, g ≤ 2000 ∧ evaluated g = n := by
  refine ⟨n / 112, ?_, ?_⟩
  · omega
  · unfold evaluated
    omega

theorem historicalTotal :
    evaluated (37 + 154 + 76 + 122 + 137) = 58912 := by decide

#print axioms validCount
#print axioms recoverGenerations
#print axioms historicalTotal

end Replay

namespace Replay

-- Model the negated loop guard at normal termination.
theorem imperfectExhaustsBudget (g score : Nat) (bound : g ≤ 2000)
    (stop : ¬ (g < 2000 ∧ score < 512)) (imperfect : score < 512) :
    evaluated g = 224000 := by
  unfold evaluated
  omega

#print axioms imperfectExhaustsBudget
end Replay

namespace Replay

-- Idealized durations in ticks. Fixed job costs, no overlap penalty.
theorem twoWorkerBound (a b : Nat) :
    a + b ≤ 2 * max a b ∧ (a + b = 2 * max a b ↔ a = b) := by
  cases Nat.le_total a b with
  | inl h => rw [Nat.max_eq_right h]; omega
  | inr h => rw [Nat.max_eq_left h]; omega

#print axioms twoWorkerBound
end Replay
