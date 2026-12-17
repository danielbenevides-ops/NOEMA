import Std
namespace Transfer
-- Positive and negative labels for one truth-table cell.
def costs (p n : Nat) (old : Bool) (w : Nat) : Nat × Nat :=
  (p + if old then w else 0, n + if old then 0 else w)
def vote (p n : Nat) (old : Bool) (w : Nat) : Bool :=
  decide ((costs p n old w).2 < (costs p n old w).1)

theorem optimal (p n w : Nat) (old : Bool) :
    let c := costs p n old w
    (if vote p n old w then c.2 else c.1) = min c.1 c.2 := by
  simp only [vote, decide_eq_true_eq]
  split <;> omega

theorem locked (p n w : Nat) (old : Bool) (h : p+n < w) :
    vote p n old w = old := by
  cases old <;> simp [vote, costs] <;> omega

theorem gap (fresh library : Nat) (h : library ≤ fresh + 2) :
    library - fresh ≤ 2 := by omega

#print axioms optimal
#print axioms locked
#print axioms gap
end Transfer
