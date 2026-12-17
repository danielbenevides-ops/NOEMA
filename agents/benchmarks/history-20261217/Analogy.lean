import Std
def transform (p : Fin 24 → Fin 24) (s : Fin 24 → Bool) (x : Fin 24 → Bool) (j : Fin 24) := xor (x (p j)) (s j)
theorem composeTransform (p q : Fin 24 → Fin 24) (s t x : Fin 24 → Bool) (j : Fin 24) :
 transform q t (transform p s x) j = transform (p ∘ q) (fun k => xor (s (q k)) (t k)) x j := by
  simp [transform, Function.comp_def]
