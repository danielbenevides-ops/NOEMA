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

namespace Replay

-- Strided dispatch of eight offsets to two workers with four slots each.
theorem uniqueSlot (offset : Nat) (h : offset < 8) :
    offset % 2 < 2 ∧ offset / 2 < 4 ∧
    offset % 2 + 2 * (offset / 2) = offset ∧
    ∀ w j : Nat, w < 2 → j < 4 → w + 2 * j = offset →
      w = offset % 2 ∧ j = offset / 2 := by
  refine ⟨by omega, by omega, by omega, ?_⟩
  intro w j hw _hj heq
  omega

theorem fixedBudget : 24 * 8 * evaluated 96 = 2064384 := by decide

#print axioms uniqueSlot
#print axioms fixedBudget
end Replay

namespace Replay

-- For positive hit denominators, compare cost per hit by cross multiplication.
theorem extensionCriterion (cost hits extraCost extraHits : Nat) :
    (cost + extraCost) * hits < cost * (hits + extraHits) ↔
    extraCost * hits < cost * extraHits := by
  rw [Nat.add_mul, Nat.mul_add]
  omega

theorem cappedScoreCalls (g cap : Nat) :
    128 + evaluated (min g cap) ≤ 128 + evaluated cap := by
  unfold evaluated
  exact Nat.add_le_add_left (Nat.mul_le_mul_left _ (Nat.min_le_right g cap)) _

#print axioms extensionCriterion
#print axioms cappedScoreCalls
end Replay

namespace Replay

-- A strict improvement on the deadline resets the counter before testing.
def stalled (p last current : Nat) (improved : Bool) : Prop :=
  current - (if improved then current else last) ≥ p

theorem patienceBoundary (p last current : Nat) (hp : 0 < p) :
    (¬ stalled p last current true) ∧
    (stalled p last current false ↔ last + p ≤ current) := by
  simp [stalled]
  omega

#print axioms patienceBoundary
end Replay

namespace Replay

def patience9 (gain gap diversity : Nat) : Nat :=
  8 + (if gain ≥ 8 then 8 else 0) + (if gap ≤ 96 then 8 else 0) +
  (if diversity ≥ 8 then 4 else 0)

theorem hybridLimits (gain gap diversity : Nat) :
    8 ≤ patience9 gain gap diversity ∧ patience9 gain gap diversity ≤ 28 := by
  unfold patience9
  split <;> split <;> split <;> omega

theorem hybridDeadline (gain gap diversity step last : Nat)
    (h : step - last ≥ 28) : step - last ≥ patience9 gain gap diversity :=
  Nat.le_trans (hybridLimits gain gap diversity).2 h

#print axioms hybridLimits
#print axioms hybridDeadline
end Replay

namespace Replay

def simplePatience (gain gap : Nat) : Nat :=
  8 + (if gain ≥ 8 then 8 else 0) + (if gap ≤ 96 then 8 else 0)

theorem diversityBonus (gain gap diversity : Nat) :
    patience9 gain gap diversity = simplePatience gain gap +
      (if diversity ≥ 8 then 4 else 0) := by rfl

theorem simpleStopsNoLater (gain gap diversity idle : Nat)
    (h : idle ≥ patience9 gain gap diversity) :
    idle ≥ simplePatience gain gap := by
  rw [diversityBonus] at h
  omega

#print axioms diversityBonus
#print axioms simpleStopsNoLater
end Replay
