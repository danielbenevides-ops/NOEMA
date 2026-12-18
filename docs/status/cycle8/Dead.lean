import Program
namespace Status

-- Conservative: even copy retains its previous destination as live.
def live : List Instr → List (Fin 8)
  | [] => [0]
  | i :: p => if i.dst ∈ live p then i.src :: live p else live p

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
      have H : ∀ k ∈ live p, s k = t k := fun k hk => h k (by simp [hk])
      simp only [step, H i.dst hd, H j hj, h i.src (by simp)]
    · simp only [live, if_neg hd] at h
      simp only [prune, if_neg hd, List.foldl_cons]
      apply ih
      intro j hj
      have ne : j ≠ i.dst := fun eq => hd (eq ▸ hj)
      simp [step, ne, h j hj]

theorem pruneCorrect {w : Nat} (p : List Instr) (s : Reg w) :
    (p.foldl step s) 0 = ((prune p).foldl step s) 0 :=
  agree p s s (by intros; rfl)

#print axioms pruneCorrect
end Status
