import Std

namespace Guard

def budget (age : Nat) (weight : Int) : Nat :=
  if age ≤ 24 ∨ weight < 8 then 6 else 1

def update (w : Int) (correct : Bool) : Int :=
  max (-16) (min 16 (w + if correct then 1 else -1))

def rate (proposal : Int) : Int := max 100 (min 320 proposal)

theorem bounded (age : Nat) (w : Int) :
    1 ≤ budget age w ∧ budget age w ≤ 6 := by
  unfold budget
  split <;> omega

theorem stable (age : Nat) (w : Int) (ha : age > 24) (hw : 8 ≤ w) :
    budget age w = 1 := by
  unfold budget
  split <;> omega

theorem weights (w : Int) (b : Bool) :
    -16 ≤ update w b ∧ update w b ≤ 16 := by
  unfold update
  omega

theorem rates (x : Int) : 100 ≤ rate x ∧ rate x ≤ 320 := by
  unfold rate
  omega

def cost : List (Nat × Int) → Nat
  | [] => 0
  | (a,w) :: xs => budget a w + cost xs

theorem total (xs : List (Nat × Int)) :
    xs.length ≤ cost xs ∧ cost xs ≤ 6 * xs.length := by
  induction xs with
  | nil => simp [cost]
  | cons p xs ih =>
    rcases p with ⟨a,w⟩
    have := bounded a w
    simp only [List.length_cons, cost]
    omega

#print axioms bounded
#print axioms stable
#print axioms weights
#print axioms rates
#print axioms total
end Guard
