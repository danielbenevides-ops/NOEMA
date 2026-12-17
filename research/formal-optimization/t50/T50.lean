import Std
namespace Noema50
variable {S : Type}
abbrev F (S : Type) := S → S
def run (w : List (F S)) (s : S) := w.foldl (fun x f => f x) s
def sync (f : F S) := ∀ x y, f x = f y
def inj (f : F S) := ∀ ⦃x y⦄, f x = f y → x = y
def agree (q f g : F S) := ∀ x, q (f x) = q (g x)
def commute (f g : F S) := ∀ x, f (g x) = g (f x)
variable (u v w : List (F S)) (f g h q : F S) (x y : S)

-- Composition and partitioning
theorem split : run (u ++ v) x = run v (run u x) := by simp [run, List.foldl_append]
theorem chunks : run (u ++ v ++ w) x = run w (run v (run u x)) := by rw [split, split]
theorem fuse : run (f::g::w) x = run ((g ∘ f)::w) x := rfl
theorem block (b : List (List (F S))) : run b.join x = run (b.map run) x := by
  induction b generalizing x with
  | nil => rfl
  | cons a b ih => simp only [List.join, split, List.map_cons]; exact ih (run a x)
theorem replaceWord (e : run u = run v) : run (w ++ u ++ [f]) x = run (w ++ v ++ [f]) x := by
  rw [split, split, e, split (w ++ v), split]

-- Synchronizing transformations
theorem syncPost (a : sync f) : sync (g ∘ f) := fun i j => congrArg g (a i j)
theorem syncPre (a : sync f) : sync (f ∘ g) := fun i j => a (g i) (g j)
theorem cut (a : sync (run v)) : run (u ++ v) x = run v y := by rw [split]; exact a _ _
theorem internalCut (a : sync (run v)) : run (u ++ v ++ w) x = run (v ++ w) y := by
  rw [split, cut u v x y a, split]
theorem reset (z : S) : run (u ++ (fun _ => z)::w) x = run w z := by rw [split]; rfl

-- Reverse evaluation and early exit, reverse list supplied by caller
def back (q : F S) : List (F S) → F S
  | [] => q
  | a::as => back (q ∘ a) as
theorem backAppend : back q (u ++ v) = back (back q u) v := by
  induction u generalizing q with
  | nil => rfl
  | cons a _ ih => exact ih (q ∘ a)
theorem reverseRun : back q w.reverse x = q (run w x) := by
  induction w generalizing x with
  | nil => rfl
  | cons a as ih => rw [List.reverse_cons, backAppend]; exact ih (a x)
theorem suffixStop (a : sync (back q v)) : back q (v ++ u) x = back q v y := by
  rw [backAppend]
  induction u generalizing x with
  | nil => exact a _ _
  | cons b bs ih =>
    have e : (back q v ∘ b) = back q v := funext fun i => a _ _
    rw [back, e]; exact ih x
def stop (z : S) (test : F S → Bool) (q : F S) : List (F S) → F S
  | [] => q
  | a::as => if test q then fun _ => q z else stop z test (q ∘ a) as
theorem stopSound (z : S) (test : F S → Bool) (ok : ∀ p, test p = true → sync p) :
    stop z test q w x = back q w x := by
  induction w generalizing q with
  | nil => rfl
  | cons a as ih =>
    rw [stop]; split
    · rename_i ht
      exact (suffixStop (a::as) [] q x z (ok q ht)).symm
    · exact ih (q ∘ a)
theorem pipeline (z : S) (test : F S → Bool) (ok : ∀ p, test p = true → sync p)
    (b : List (List (F S))) :
    stop z test id (b.map run).reverse x = run b.join x := by
  rw [stopSound _ _ _ _ _ ok, reverseRun, block]; rfl

-- Invertible inputs
theorem injComp (a : inj f) (b : inj g) : inj (g ∘ f) := fun _ _ e => a (b e)
theorem injRun (a : ∀ p ∈ w, inj p) : inj (run w) := by
  induction w with
  | nil => exact fun _ _ e => e
  | cons p ps ih =>
    exact injComp p (run ps) (a p (by simp)) (ih fun t ht => a t (by simp [ht]))
theorem noSync (a : inj f) (d : x ≠ y) : ¬ sync f := fun b => d (a (b x y))
theorem noCut (a : ∀ p ∈ w, inj p) (d : x ≠ y) : run w x ≠ run w y :=
  fun e => d (injRun w a e)
theorem essential (a : inj (run w)) (d : f x ≠ g x) :
    run (f::w) x ≠ run (g::w) x := fun e => d (a e)

-- Context-aware substitution
theorem after (a : agree q f g) : agree (h ∘ q) f g := fun i => congrArg h (a i)
theorem before (a : agree q f g) : agree q (f ∘ h) (g ∘ h) := fun i => a (h i)
theorem chain (a : agree q f g) (b : agree q g h) : agree q f h := fun i => (a i).trans (b i)
theorem erase (a : agree (run w) f id) : run (f::w) x = run w x := a x
theorem localReplace (a : agree (run w) (run u) (run v)) :
    run (u ++ w) x = run (v ++ w) x := by rw [split, split]; exact a x

-- Local reduction rules
theorem cancel (a : ∀ i, g (f i) = i) : run (f::g::w) x = run w x :=
  congrArg (run w) (a x)
theorem absorb (a : ∀ i, g (f i) = g i) : run (f::g::w) x = run (g::w) x :=
  congrArg (run w) (a x)
theorem idem (a : ∀ i, f (f i) = f i) : run (f::f::w) x = run (f::w) x :=
  absorb w f f x a
theorem swap (a : commute f g) : run (g::f::w) x = run (f::g::w) x :=
  congrArg (run w) (a x)
theorem braid (a : ∀ i, f (g (f i)) = g (f (g i))) :
    run (f::g::f::w) x = run (g::f::g::w) x := congrArg (run w) (a x)

-- Moving operations across a region
theorem move (a : ∀ p ∈ w, commute f p) : f (run w x) = run w (f x) := by
  induction w generalizing x with
  | nil => rfl
  | cons p ps ih =>
    change f (run ps (p x)) = run ps (p (f x))
    rw [ih (p x) (fun t ht => a t (by simp [ht])), a p (by simp) x]
theorem distant (a : ∀ p ∈ w, commute f p) (b : ∀ i, g (f i) = i) :
    run (f::(w ++ [g])) x = run w x := by
  change run (w ++ [g]) (f x) = _
  rw [split, ← move w f x a]; exact b _
theorem hoist (a : ∀ p ∈ w, commute f p) : run (w ++ [f]) x = run (f::w) x := by
  rw [split]; exact move w f x a
theorem parallel (a : ∀ p ∈ u, ∀ t ∈ v, commute p t) :
    run (u ++ v) x = run (v ++ u) x := by
  induction u generalizing x with
  | nil => simp
  | cons p ps ih =>
    rw [split, split]
    change run v (run ps (p x)) = run ps (p (run v x))
    rw [move v p x (a p (by simp)), ← split, ← split]
    exact ih _ (fun t ht => a t (by simp [ht]))
theorem fixed (a : ∀ p ∈ w, p x = x) : run w x = x := by
  induction w with
  | nil => rfl
  | cons p ps ih =>
    change run ps (p x) = x
    rw [a p (by simp)]; exact ih (fun t ht => a t (by simp [ht]))

-- State compression via a homomorphism
variable {T : Type} (enc : S → T) (liftOp : F S → F T)
def sim (e : S → T) (l : F S → F T) (p : F S) := ∀ i, e (p i) = l p (e i)
theorem simulate (a : ∀ p ∈ w, sim enc liftOp p) :
    enc (run w x) = run (w.map liftOp) (enc x) := by
  induction w generalizing x with
  | nil => rfl
  | cons p ps ih =>
    change enc (run ps (p x)) = run (ps.map liftOp) (liftOp p (enc x))
    rw [ih (p x) (fun t ht => a t (by simp [ht])), a p (by simp) x]
theorem quotientState (a : ∀ p ∈ w, sim enc liftOp p) (b : enc x = enc y) :
    enc (run w x) = enc (run w y) := by
  rw [simulate w x enc liftOp a, simulate w y enc liftOp a, b]
theorem decode (dec : T → S) (a : ∀ p ∈ w, sim enc liftOp p) (b : ∀ i, dec (enc i) = i) :
    dec (run (w.map liftOp) (enc x)) = run w x := by rw [← simulate w x enc liftOp a, b]
theorem observable (a : ∀ p ∈ w, sim enc liftOp p) (b : sync (run (w.map liftOp))) :
    enc (run w x) = enc (run w y) := by
  rw [simulate w x enc liftOp a, simulate w y enc liftOp a]; exact b _ _
theorem liftSync (a : ∀ p ∈ w, sim enc liftOp p) (b : sync (run (w.map liftOp)))
    (c : ∀ i j, enc i = enc j → i = j) : sync (run w) :=
  fun i j => c _ _ (observable w i j enc liftOp a b)

-- Reachability and restricted cuts
variable (P : S → Prop)
theorem invariant (a : P x) (b : ∀ p ∈ w, ∀ i, P i → P (p i)) : P (run w x) := by
  induction w generalizing x with
  | nil => exact a
  | cons p ps ih => exact ih _ (b p (by simp) _ a) (fun t ht => b t (by simp [ht]))
theorem restrictCut (a : P (run u x)) (b : ∀ i, P i → run v i = y) :
    run (u ++ v) x = y := by rw [split]; exact b _ a
theorem guard (a : P x) (b : ∀ p ∈ u, ∀ i, P i → P (p i))
    (c : ∀ i, P i → f i = i) : run (u ++ [f]) x = run u x := by
  rw [split]; exact c _ (invariant u x P a b)
theorem prune (a : P (run u x)) (b : ∀ i, P i → run v i = run w i) :
    run (u ++ v) x = run (u ++ w) x := by rw [split, split]; exact b _ a
theorem witness (a : P x) (b : P y) (c : f x ≠ f y) :
    ¬ (∀ i j, P i → P j → f i = f j) := fun e => c (e _ _ a b)

-- Integer cost bounds, in a common unit
variable (base overhead work n k : Nat)
theorem breakEven (a : overhead + work < base) : overhead < base - work := by omega
theorem target (a : 10000 * (overhead + work) ≤ base) : overhead ≤ base / 10000 := by omega
theorem serialBarrier (a : 10000 * overhead > base) :
    ¬ (10000 * (overhead + work) ≤ base) := by omega
theorem onePass (a : overhead ≥ base) : ¬ (overhead + work < base) := by omega
theorem visits (a : 4*k ≤ n) : (n-4*k)/4 + k = n/4 := by omega

#print axioms split
#print axioms chunks
#print axioms fuse
#print axioms block
#print axioms replaceWord
#print axioms syncPost
#print axioms syncPre
#print axioms cut
#print axioms internalCut
#print axioms reset
#print axioms backAppend
#print axioms reverseRun
#print axioms suffixStop
#print axioms stopSound
#print axioms pipeline
#print axioms injComp
#print axioms injRun
#print axioms noSync
#print axioms noCut
#print axioms essential
#print axioms after
#print axioms before
#print axioms chain
#print axioms erase
#print axioms localReplace
#print axioms cancel
#print axioms absorb
#print axioms idem
#print axioms swap
#print axioms braid
#print axioms move
#print axioms distant
#print axioms hoist
#print axioms parallel
#print axioms fixed
#print axioms simulate
#print axioms quotientState
#print axioms decode
#print axioms observable
#print axioms liftSync
#print axioms invariant
#print axioms restrictCut
#print axioms guard
#print axioms prune
#print axioms witness
#print axioms breakEven
#print axioms target
#print axioms serialBarrier
#print axioms onePass
#print axioms visits
end Noema50
