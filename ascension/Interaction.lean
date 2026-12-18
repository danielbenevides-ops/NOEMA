import Lean
namespace Ascension.Interaction

def sign (x : Bool) : Int := if x then -1 else 1

theorem pair (x y : Bool) :
    sign (xor x y) = sign x * sign y := by
  cases x <;> cases y <;> decide

theorem parity (x y z : Bool) :
    sign (xor (xor x y) z) = sign x * sign y * sign z := by
  rw [pair, pair]

theorem mux (x y z : Bool) :
    2 * sign (if x then y else z) =
    sign y + sign z - sign x * sign y + sign x * sign z := by
  cases x <;> cases y <;> cases z <;> decide

-- Any classifier depending only on a common window must return the same
-- prediction on the two histories and hence miss one of opposite labels.
theorem outsideWindow {W : Type} (f : W → Bool) (a b : W)
    (same : a = b) (label : Bool) :
    f a ≠ label ∨ f b ≠ !label := by
  subst b
  cases label <;> cases f a <;> decide

#print axioms pair
#print axioms parity
#print axioms mux
#print axioms outsideWindow
end Ascension.Interaction
