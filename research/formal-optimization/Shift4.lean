import Std

namespace Shift4
abbrev Op := Fin 7
abbrev State := Fin 8

def step (s : State) (i : Nat) : State :=
  if h : s.val = i ∧ i < 7 then ⟨i+1, by omega⟩
  else if h : s.val = i+1 then ⟨i, by omega⟩ else s

def direct (s : State) : List Op → State
  | [] => s
  | i::xs => direct (step s i.val) xs

def pack (a b c d : Op) : Fin 4096 :=
  ⟨a.val + 8*b.val + 64*c.val + 512*d.val, by omega⟩

def entry (k : Fin 4096) (s : State) : State :=
  step (step (step (step s (k.val % 8)) (k.val / 8 % 8))
    (k.val / 64 % 8)) (k.val / 512 % 8)

theorem lookup (a b c d : Op) (s : State) :
    entry (pack a b c d) s =
    step (step (step (step s a.val) b.val) c.val) d.val := by
  unfold entry pack
  simp only
  congr 1
  · congr 1
    · congr 1
      · congr 1 <;> omega
      · omega
    · omega
  · omega

def fused (s : State) : List Op → State
  | a::b::c::d::xs => fused (entry (pack a b c d) s) xs
  | xs => direct s xs

theorem correct (s : State) (xs : List Op) :
    fused s xs = direct s xs := by
  match xs with
  | [] | [_] | [_,_] | [_,_,_] => rfl
  | a::b::c::d::ys =>
    rw [fused, correct (entry (pack a b c d) s) ys, lookup]
    rfl
termination_by xs.length

#print axioms correct
end Shift4
