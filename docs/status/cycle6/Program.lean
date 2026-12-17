import Projection
namespace Status
inductive Op where
  | add | xor | mul | copy | sub | band

structure Instr where
  op : Op
  dst : Fin 8
  src : Fin 8

abbrev Reg (w : Nat) := Fin 8 → BitVec w

def calcOp {w : Nat} (op : Op) (a b : BitVec w) : BitVec w :=
  match op with
  | .add => a + b
  | .xor => a ^^^ b
  | .mul => a * b
  | .copy => b
  | .sub => a - b
  | .band => a &&& b

def step {w : Nat} (s : Reg w) (i : Instr) : Reg w :=
  fun j => if j = i.dst then calcOp i.op (s i.dst) (s i.src) else s j

def narrow (s : Reg 32) : Reg 8 := fun j => low (s j)

theorem opLow (op : Op) (a b : BitVec 32) :
    low (calcOp op a b) = calcOp op (low a) (low b) := by
  obtain ⟨ha, hs, hm, hx, hb⟩ := projection a b
  cases op <;> simp [calcOp, ha, hs, hm, hx, hb]

theorem stepLow (s : Reg 32) (i : Instr) :
    narrow (step s i) = step (narrow s) i := by
  funext j
  by_cases h : j = i.dst <;> simp [narrow, step, h, opLow]

theorem programLow (p : List Instr) (s : Reg 32) :
    narrow (p.foldl step s) = p.foldl step (narrow s) := by
  induction p generalizing s with
  | nil => rfl
  | cons i rest ih => simp only [List.foldl_cons, ih, stepLow]

#print axioms programLow
end Status
