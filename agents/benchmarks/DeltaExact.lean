import Lean
theorem deltaExact (rest old new : Int) :
    (rest + old) + (new - old) = rest + new := by omega
#print axioms deltaExact
