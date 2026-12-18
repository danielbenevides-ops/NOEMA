import Std
def upd (x : Nat → Nat) (i : Nat) (f : Nat → Nat) := fun j => if j = i then f (x j) else x j
theorem independent (x : Nat → Nat) (i j : Nat) (f g : Nat → Nat) (h : i ≠ j) :
 upd (upd x i f) j g = upd (upd x j g) i f := by
 funext k
 by_cases a : k = i
 · subst k
   simp [upd, h]
 · by_cases b : k = j
   · subst k
     simp [upd, a]
   · simp [upd, a, b]
