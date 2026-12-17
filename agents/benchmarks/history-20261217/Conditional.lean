import Std
def compileChain {α : Type} (fs : List (α → α)) (x : α) := fs.foldl (fun v f => f v) x
theorem chainAppend {α : Type} (fs gs : List (α → α)) (x : α) :
 compileChain (fs ++ gs) x = compileChain gs (compileChain fs x) := by
 simp [compileChain, List.foldl_append]
