import Dead

namespace Status

-- Each example has its own starting state and fixed reward function.
def fitness {w : Nat} (p : List Instr)
    (examples : List (Reg w × (BitVec w → Nat))) : Nat :=
  examples.foldl (fun total e => total + e.2 ((p.foldl step e.1) 0)) 0

theorem reuseScore {w : Nat} (parent child : List Instr)
    (examples : List (Reg w × (BitVec w → Nat)))
    (same : prune parent = prune child) :
    fitness parent examples = fitness child examples := by
  have out : ∀ s : Reg w, (parent.foldl step s) 0 = (child.foldl step s) 0 := by
    intro s
    rw [pruneCorrect parent s, pruneCorrect child s, same]
  unfold fitness
  simp only [out]

#print axioms reuseScore
end Status
