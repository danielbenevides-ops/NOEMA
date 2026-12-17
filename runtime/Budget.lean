import Std

namespace Noema.Runtime

-- Integer accounting for a full eight-generation decision.
def cost (restart : Bool) : Nat :=
  (if restart then 128 else 0) + 8 * 112

theorem fits (spent cap : Nat) (r : Bool)
    (h : spent + cost r ≤ cap) :
    spent + 896 ≤ cap ∧ (r = true → spent + 1024 ≤ cap) := by
  cases r <;> simp [cost] at * <;> omega

theorem partialFits (spent cap : Nat) (h : spent ≤ cap) :
    spent + 112 * min 8 ((cap - spent) / 112) ≤ cap := by
  have hmin := Nat.min_le_right 8 ((cap - spent) / 112)
  omega

theorem decreases (left : Nat) (r : Bool) (h : cost r ≤ left) :
    left - cost r < left := by
  cases r <;> simp [cost] at * <;> omega

#print axioms fits
#print axioms partialFits
#print axioms decreases
end Noema.Runtime

namespace Noema.Runtime
theorem tailIndex (left : Nat) (lo : 112 ≤ left) (hi : left < 896) :
    1 ≤ left / 112 ∧ left / 112 < 8 ∧
    112 * (left / 112) ≤ left ∧ left < 112 * (left / 112 + 1) := by
  omega
#print axioms tailIndex
end Noema.Runtime

namespace Noema.Runtime
theorem bootstrapThreshold (votes : Nat) :
    26 ≤ votes ↔ 80 * 32 ≤ 100 * votes := by
  omega
#print axioms bootstrapThreshold
end Noema.Runtime

namespace Noema.Runtime
theorem regretBalance (both keepOnly resetOnly : Nat) :
    (both + resetOnly : Int) - (both + keepOnly : Int) =
    (resetOnly : Int) - keepOnly := by
  omega
#print axioms regretBalance
end Noema.Runtime

namespace Noema.Runtime
theorem informativePair (a b : Nat) (ha : a ≤ 1) (hb : b ≤ 1) :
    (a ≠ b ↔ (a : Int) - b = 1 ∨ (b : Int) - a = 1) := by
  omega
#print axioms informativePair
end Noema.Runtime

namespace Noema.Runtime
theorem pairReservation (spent limit keep reset : Nat)
    (reserve : spent + 16384 ≤ limit)
    (hk : keep ≤ 8192) (hr : reset ≤ 8192) :
    spent + keep + reset ≤ limit := by
  omega
#print axioms pairReservation
end Noema.Runtime

namespace Noema.Runtime
theorem validationDelta (old next keep reset : Int) :
    (keep + next * (reset - keep)) - (keep + old * (reset - keep)) =
    (next - old) * (reset - keep) := by
  rw [Int.sub_mul]
  omega
#print axioms validationDelta
end Noema.Runtime

namespace Noema.Runtime
theorem validationCeiling (keep reset : Nat) (chosen : Bool) :
    (if chosen then reset else keep) ≤ max keep reset := by
  cases chosen <;> simp <;> omega
#print axioms validationCeiling
end Noema.Runtime

namespace Noema.Runtime
theorem splitCeiling (a b c d : Nat) :
    max (a+c) (b+d) ≤ max a b + max c d := by
  omega
#print axioms splitCeiling
end Noema.Runtime

namespace Noema.Runtime
theorem avoidableFailure (chosen other : Nat) (a : chosen ≤ 1) (b : other ≤ 1) :
    chosen < other ↔ chosen = 0 ∧ other = 1 := by
  omega
#print axioms avoidableFailure
end Noema.Runtime

namespace Noema.Runtime
theorem earlyRestartFits (generation : Nat) (h : generation ≤ 8) :
    128 + 112 * generation + 128 + 8 * 112 ≤ 3712 := by
  omega
#print axioms earlyRestartFits
end Noema.Runtime
