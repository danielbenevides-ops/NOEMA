import Std
namespace NoemaCheck

def step (s : Int) (newHit oldHit : Bool) : Int :=
  max (-40) (min 40 (s + (if newHit then 1 else 0) - (if oldHit then 1 else 0)))

theorem bounded (s : Int) (a b : Bool) : -40 ≤ step s a b ∧ step s a b ≤ 40 := by
  unfold step
  omega

theorem unchanged (s : Int) (a : Bool) (h : -40 ≤ s ∧ s ≤ 40) :
    step s a a = s := by
  unfold step
  omega

theorem recover (s : Int) (h : -40 ≤ s ∧ s ≤ 3) :
    step s true false = s + 1 := by
  unfold step
  simp
  omega

def promote (candidate fixed margin : Nat) (worst : Int) : Bool :=
  decide (max fixed margin + 2 ≤ candidate ∧ 0 ≤ worst)

theorem safeDev (c f m : Nat) (w : Int) (h : promote c f m w = true) :
    f+2 ≤ c ∧ m+2 ≤ c ∧ 0 ≤ w := by
  simp [promote] at h
  omega

#print axioms bounded
#print axioms unchanged
#print axioms recover
#print axioms safeDev
end NoemaCheck
