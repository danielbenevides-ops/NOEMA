import Lean

namespace Ascension.Clock

abbrev Block := Fin 32 → Float
abbrev Memory := Block × Block × Block

-- Pure reference semantics. Each child receives the committed parent state.
def hold (enabled : Bool) (old candidate : Block) : Block :=
  if enabled then candidate else old

def masked (fast : Block → Block) (mid slow : Block → Block → Block)
    (m s : Bool) (x : Memory) : Memory :=
  let a := fast x.1
  let b := hold m x.2.1 (mid a x.2.1)
  let c := hold s x.2.2 (slow b x.2.2)
  (a, b, c)

def skipped (fast : Block → Block) (mid slow : Block → Block → Block)
    (m s : Bool) (x : Memory) : Memory :=
  let a := fast x.1
  let b := if m then mid a x.2.1 else x.2.1
  let c := if s then slow b x.2.2 else x.2.2
  (a, b, c)

theorem sameState (fast : Block → Block) (mid slow : Block → Block → Block)
    (m s : Bool) (x : Memory) :
    skipped fast mid slow m s x = masked fast mid slow m s x := by
  rfl

theorem bothHeld (fast : Block → Block) (mid slow : Block → Block → Block)
    (x : Memory) :
    skipped fast mid slow false false x = (fast x.1, x.2.1, x.2.2) := by
  rfl

-- Count only the three dense recurrent 32 × 32 products.
def macs (m s : Bool) : Nat :=
  32 * 32 * (1 + (if m then 1 else 0) + (if s then 1 else 0))

theorem stepBounds (m s : Bool) :
    1024 ≤ macs m s ∧ macs m s ≤ 3072 := by
  cases m <;> cases s <;> decide

theorem saved (m s : Bool) :
    macs m s + (if m then 0 else 1024) + (if s then 0 else 1024) = 3072 := by
  cases m <;> cases s <;> decide

#print axioms sameState
#print axioms bothHeld
#print axioms stepBounds
#print axioms saved

end Ascension.Clock

namespace Ascension.Clock

-- Out-of-range history is already zero-padded by the caller.
def delay (d : Nat) (x : Nat → Block) (t : Nat) : Block :=
  if t < d then fun _ => 0 else x (t-d)

theorem bypassCascade (x : Nat → Block) (t : Nat) :
    delay 4 (delay 2 x) t = delay 6 x t := by
  unfold delay
  split
  · split
    · rfl
    · omega
  · split
    · split
      · rfl
      · omega
    · split
      · omega
      · rw [Nat.sub_sub]

#print axioms bypassCascade
end Ascension.Clock
