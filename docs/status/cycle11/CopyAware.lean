import Program
namespace Status.CopyAware

def isCopy : Op → Bool
  | .copy => true
  | _ => false
def live : List Instr → List (Fin 8)
  | [] => [0]
  | i :: p => if i.dst ∈ live p then
      i.src :: (live p).filter (fun j => !(isCopy i.op && j == i.dst))
    else live p

def prune : List Instr → List Instr
  | [] => []
  | i :: p => if i.dst ∈ live p then i :: prune p else prune p

theorem agree {w : Nat} (p : List Instr) (s t : Reg w)
    (h : ∀ j ∈ live p, s j = t j) :
    (p.foldl step s) 0 = ((prune p).foldl step t) 0 := by
  induction p generalizing s t with
  | nil => exact h 0 (by simp [live])
  | cons i p ih =>
    by_cases hd : i.dst ∈ live p
    · simp only [live, if_pos hd] at h
      simp only [prune, if_pos hd, List.foldl_cons]
      apply ih
      intro j hj
      have hs := h i.src (by simp)
      by_cases he : j = i.dst
      · subst j
        by_cases hc : isCopy i.op = true
        · have op : i.op = .copy := by
            cases hp : i.op <;> simp [hp, isCopy] at hc ⊢
          simp [step, op, calcOp, hs]
        · have eq := h i.dst (by simp [hd, hc])
          simp [step, eq, hs]
      · have eq := h j (by simp [hj, he])
        simp [step, he, eq]
    · simp only [live, if_neg hd] at h
      simp only [prune, if_neg hd, List.foldl_cons]
      apply ih
      intro j hj
      have ne : j ≠ i.dst := fun eq => hd (eq ▸ hj)
      simp [step, ne, h j hj]

theorem pruneCorrect {w : Nat} (p : List Instr) (s : Reg w) :
    (p.foldl step s) 0 = ((prune p).foldl step s) 0 :=
  agree p s s (by intros; rfl)

-- A self-copy must preserve the dependency on the preceding write.
example : (prune [⟨.add, 0, 1⟩, ⟨.copy, 0, 0⟩]).length = 2 := by decide
-- A different source overwrites the old destination.
example : (prune [⟨.add, 0, 1⟩, ⟨.copy, 0, 2⟩]).length = 1 := by decide

#print axioms pruneCorrect
end Status.CopyAware
