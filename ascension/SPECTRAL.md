# Issue 4 · Spectral radius and bounded topology evolution

**Decision** Keep both search policies experimental. Scaling the reservoir
substantially changed lag-7 recall. Searching the wiring improved mean
test accuracy relative to the fixed octahedron at each search radius.
The paired comparisons with uniform random search remain inconclusive.

## Protocol

The [initial design](https://github.com/danielbenevides-ops/NOEMA/issues/4#issuecomment-7816025786)
uses seeds 200–219. After seeing the fixed controls, we registered a
[follow-up](https://github.com/danielbenevides-ops/NOEMA/issues/4#issuecomment-7816066309)
at the upper endpoint with fresh seeds 300–319. Never attribute differences
between cohorts to radius alone. Compare within a cohort for that purpose.

Reuse the [cycle 2](TOPOLOGY.md) masks, Gaussian initialization, tanh
recurrence and ridge readout. Each seed has independent RNG streams for raw
weights, shuffle, embedding, train, validation, test and both proposal policies.
Each sequence contains 2048 independent uniform symbols from four classes.
Score 2041 predictions of the symbol seven steps before the current input.
Chance accuracy is 25%. Fit on train only. Reset state on every sequence.
The selector sees only integer validation counts. Both searches finish before
generating test data. All methods within a seed share weights before masking,
embeddings and sequences. Each final genome is specific to its initialization.

For the original row-normalized matrix W, let r = max |λ(W)|. Given r > 0,
set A = (ρ/r)W. The characteristic polynomial obeys
det(zI − A) = (ρ/r)^96 det((zr/ρ)I − W), hence the eigenvalues scale by
ρ/r and the radius becomes ρ. The positive scale preserves the zero pattern
in real arithmetic. We recompute eigenvalues in float64 after storing A in
float32 and require relative error ≤ 1e−5. This changes recurrent dynamics
and row norms. Matching radius neither guarantees contraction nor matches
singular values or transient amplification. No Lean certification claimed.

## Genome and selection

A six-digit derangement p encodes the missing source p[i] in destination
row i, in addition to the excluded diagonal. The octahedron is 103254.
Each row omits two distinct groups. Each column is omitted by its own row
and exactly one different row because p is bijective. Thus every unit has
4 × 16 = 64 inputs and outputs, giving 6144 allowed scalar coefficients.
A mutation swaps two entries and rejects fixed points. This preserves the
permutation and both degrees. The 265 labeled derangements include
isomorphic graphs. Their placement relative to the fixed weights matters.

Both policies start at the octahedron and score 12 further distinct genomes
per seed. Local search samples uniformly among unseen valid swaps from the
incumbent, falling back to the highest-scoring archived parent with unseen
neighbors. Random search samples uniformly without replacement from all
other unseen genomes. Strict validation improvements replace the incumbent.
Ties and regressions preserve it. The archive retains rejected proposals
for replay. No candidate can modify scoring, budget, code or production
weights. Matrix multiplies remain dense. No throughput claim.

## Held-out results

Mean accuracy (%) for fixed wiring, seeds 200–219. Base uses row norm 0.8
with no radius correction. Its mean radius ranged from 0.836 to 0.845.

| Wiring | Base | ρ=0.5 | ρ=0.8 | ρ=1.1 | ρ=1.4 |
|---|---:|---:|---:|---:|---:|
| Octa | 28.60 | 25.08 | 27.77 | 36.12 | 44.52 |
| Cycle | 28.58 | 25.18 | 27.94 | 35.84 | 44.23 |
| Shuffle | 28.72 | 25.40 | 27.86 | 36.14 | 44.12 |
| Dense | 28.90 | 25.19 | 27.72 | 36.41 | 44.50 |

For each search cohort, test accuracy (%) and paired local minus random
differences in percentage points. Intervals use the 2.5 and 97.5 percentiles
of 20,000 bootstrap means, sampling paired seeds with replacement (seed 447).
These are descriptive intervals without multiple-comparison correction.

| Seeds | ρ | Octa | Random | Local | Local minimum | Difference [95% interval] | Wins/losses | Worst difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 200–219 | 1.1 | 36.12 | 38.73 | 39.28 | 35.42 | +0.56 [−0.31, +1.37] | 12/8 | −3.28 |
| 300–319 | 1.4 | 46.06 | 47.97 | 48.71 | 43.17 | +0.74 [−0.32, +1.79] | 13/7 | −3.87 |

Local beat fixed octa in 19/20 and 16/20 seeds, respectively. Worst
deficits were 0.05 and 1.76 points. Of 240 local proposals per cohort,
60 and 46 improved validation incumbents. Of 240 random proposals per
cohort, 45 and 37 did. Across both cohorts these are 960 proposal
evaluations plus 80 initial scores, with possible overlap across searches.
Local validation gains averaged 3.79 points in each cohort, above test
gains of 3.16 and 2.65. No universal winner or Qwen transfer established.
The largest radius tested led this grid. An optimum is still unknown.

## Reproduce

Same Linux x86_64 AMD EPYC 9V74 guest, Python 3.12.16, NumPy 2.3.5,
SciPy 1.17.0 and OpenBLAS 0.3.30 as earlier cycles. From repository root:

```sh
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s ascension
for radius in 1.1 1.4; do
  python ascension/spectral.py --radius "$radius" > "/tmp/rho-$radius.jsonl"
  python ascension/spectral.py --summary < "/tmp/rho-$radius.jsonl"
  cmp "/tmp/rho-$radius.jsonl" "ascension/rho-$radius.jsonl"
done
```

13 tests passed. Both cohorts reproduced the same numerical records locally.
The first replay added the explicit target field. The previous topology
benchmark also reproduced byte-for-byte. BLAS differences may alter eigenvalues
or near ties elsewhere. Rows contain seed, target, n and each sweep as
[measured radius, test correct] pairs in base then ascending grid order.
Histories record [parent or null, proposal, validation correct, incumbent].
The final test count and measured radius belong to the selected genome.

Next hypothesis: test whether genomes selected across multiple initializations
transfer to new weights, longer delays and different inputs better than
equal-budget random search. Include sensitivity to perturbations at larger radii.
