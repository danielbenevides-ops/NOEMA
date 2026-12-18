import Reuse
namespace Status
abbrev Slot := Option (List Instr × Nat)
abbrev Table := Fin 1024 → Slot
variable {w : Nat} (xs : List (Reg w × (BitVec w → Nat)))

def Valid (t : Table) : Prop :=
  ∀ i k v, t i = some (k,v) → ∃ p, prune p = k ∧ fitness p xs = v

theorem emptyValid : Valid xs (fun _ => none) := by
  intro i k v h
  contradiction

theorem replaceValid (t : Table) (h : Valid xs t) (j : Fin 1024) (p : List Instr) :
    Valid xs (fun i => if i = j then some (prune p, fitness p xs) else t i) := by
  intro i k v hs
  by_cases he : i = j
  · simp [he] at hs
    exact ⟨p, hs⟩
  · exact h i k v (by simpa [he] using hs)

theorem checkedHit (t : Table) (h : Valid xs t) (i : Fin 1024)
    (p : List Instr) (v : Nat) (hit : t i = some (prune p,v)) :
    fitness p xs = v := by
  obtain ⟨q, same, score⟩ := h i _ _ hit
  exact (reuseScore q p xs same).symm.trans score

#print axioms emptyValid
#print axioms replaceValid
#print axioms checkedHit
end Status
