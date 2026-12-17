import Std
namespace Router

def pick (a b c d : Nat) :=
  if a ≤ b ∧ a ≤ c ∧ a ≤ d then 0
  else if b ≤ c ∧ b ≤ d then 1
  else if c ≤ d then 2 else 3

def get (a b c d i : Nat) :=
  if i = 0 then a else if i = 1 then b else if i = 2 then c else d

theorem min_loss (a b c d : Nat) :
    let i := pick a b c d
    let v := get a b c d i
    i < 4 ∧ v ≤ a ∧ v ≤ b ∧ v ≤ c ∧ v ≤ d := by
  dsimp [pick]
  split
  · simp [get]; omega
  · split
    · simp [get]; omega
    · split <;> simp [get] <;> omega

def discount (base x : Nat) := (x - base) / 2

theorem monotone (base x y : Nat) (h : x ≤ y) :
    discount base x ≤ discount base y := by
  unfold discount
  omega

theorem bounded (base x ticks : Nat) (h : x ≤ 6 * ticks) :
    discount base x ≤ 6 * ticks := by
  unfold discount
  omega

theorem update (loss errors t : Nat) (h : loss ≤ 6*t) (e : errors ≤ 6) :
    loss + errors ≤ 6*(t+1) := by omega

#print axioms min_loss
#print axioms monotone
#print axioms bounded
#print axioms update
end Router
