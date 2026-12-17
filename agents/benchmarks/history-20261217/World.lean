import Std
def adjacent (a b : Fin 6) : Bool := a != b && a.val / 2 != b.val / 2
theorem symmetric : ∀ a b : Fin 6, adjacent a b = adjacent b a := by decide
theorem route : ∀ a b : Fin 6, a ≠ b →
    adjacent a b = true ∨ ([0,1,2,3,4,5] : List (Fin 6)).any (fun c => adjacent a c && adjacent c b) = true := by decide
