import Program
namespace Status
abbrev Genome := Fin 24 → Fin 256

def opcode (n : Nat) : Op :=
  match n with
  | 0 => .add
  | 1 => .xor
  | 2 => .mul
  | 3 => .copy
  | 4 => .sub
  | _ => .band

def decode (g : Genome) (i : Fin 8) : Instr :=
  { op := opcode ((g ⟨3*i.val, by omega⟩).val % 6)
    dst := ⟨(g ⟨3*i.val+1, by omega⟩).val % 8, by omega⟩
    src := ⟨(g ⟨3*i.val+2, by omega⟩).val % 8, by omega⟩ }

def slots : List (Fin 8) := [0,1,2,3,4,5,6,7]

def cached (g : Genome) := slots.map (decode g)

def inlineRun (g : Genome) (s : Reg 32) :=
  slots.foldl (fun r i => step r (decode g i)) s

theorem cacheCorrect (g : Genome) (s : Reg 32) :
    inlineRun g s = (cached g).foldl step s := by
  rfl

theorem genomeLow (g : Genome) (s : Reg 32) :
    narrow (inlineRun g s) = (cached g).foldl step (narrow s) := by
  rw [cacheCorrect, programLow]

#print axioms cacheCorrect
#print axioms genomeLow
end Status
