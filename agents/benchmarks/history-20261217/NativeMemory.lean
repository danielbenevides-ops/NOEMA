import Std
namespace NativeMemory
def update (old : Nat) (reward : Bool) : Nat :=
  old / 2 + if reward then 8 else 0
theorem bounded (old : Nat) (h : old ≤ 16) (r : Bool) :
    update old r ≤ 16 := by
  cases r <;> simp [update] <;> omega
theorem rewarded (a b : Nat) (ha : a ≤ 16) (hb : b ≤ 16) :
    update b false ≤ update a true := by
  simp [update]
  omega
end NativeMemory
