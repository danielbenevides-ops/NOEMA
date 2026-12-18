import Lean

namespace Ascension

-- The accumulator can implement any fixed reduction order, including rounding.
def cachedSteps {P V : Type} [DecidableEq P] (dot : Nat → P → V)
    (prev cur : Nat → P) (memo : Nat → V) (combine : V → V → V)
    (initial : V) (indices : List Nat) : V :=
  indices.foldl (fun acc i => combine acc
    (if cur i = prev i then memo i else dot i (cur i))) initial

theorem sameReduction {P V : Type} [DecidableEq P] (dot : Nat → P → V)
    (prev cur : Nat → P) (memo : Nat → V) (combine : V → V → V)
    (initial : V) (indices : List Nat) (valid : ∀ i, memo i = dot i (prev i)) :
    cachedSteps dot prev cur memo combine initial indices =
    indices.foldl (fun acc i => combine acc (dot i (cur i))) initial := by
  have step (i : Nat) :
      (if cur i = prev i then memo i else dot i (cur i)) = dot i (cur i) := by
    split
    · rename_i h
      rw [h, valid]
    · rfl
  unfold cachedSteps
  simp only [step]

#print axioms sameReduction
end Ascension
