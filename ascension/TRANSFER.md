# Joint search and transfer · Issue 4

**Decision** Retain the fixed reference for general transfer. Selecting on
seven-step recall favored larger radii and improved longer recall at the
expense of short recall and delayed XOR.

## Design

[Protocol](https://github.com/danielbenevides-ops/NOEMA/issues/4#issuecomment-7816284705).
Reuse the [degree and scaling invariants](SPECTRAL.md). A genome pairs a
derangement with one of 1.1, 1.4, 1.7, 2.0. There are 265 × 4 = 1060
labeled pairs. A wiring swap preserves degree and radius is recalibrated
after masking. A scale mutation leaves the mask unchanged. Neither operation
implies behavioral equivalence.

Start at 103254 and 1.4. Compare fixed, exhaustive radius only (3 proposals),
wiring only, uniform random pairs without replacement and joint evolution
(12 proposals each for the last three). Joint search chooses a uniform
unseen scale change or a uniform unseen valid swap with equal probability
when both are available. The first run failed on an empty neighborhood.
We discarded that run and restored cycle 3's fallback to the best archived
parent with available moves. Only strict improvements replace the incumbent.
Scores are cached within a seed across policies. Counts are policy proposals,
not unique evaluations across policies.

For each seed 400–419 use independent train and validation sequences of 2048
uniform four-class symbols. Fit a ridge readout (penalty 1) and maximize
validation top-1 recall at lag 7. After all selections, freeze the genome
and regenerate weights, embeddings and sequences with seed +100. Refit only
the readout on each target training sequence. Score on separate test data
with reset states. Recall predicts x[t−d] from state t. XOR predicts
x[t] XOR x[t−3] on independent binary streams. Drop the first d labels
(3 for XOR). Chance is 25% and 50% respectively. This tests architectural
transfer with retraining. Weights and readouts are not transferred.

## Results

Mean accuracy (%) over 20 paired seeds. The primary transfer score gives
equal weight to recall 3, 5, 9 and XOR. Lag 7 separately tests new weights
on the selection task. Validation improvements count strict replacements.

| Policy | Improvements / proposals | Validation 7 | Test 3 | Test 5 | Test 7 | Test 9 | XOR | Transfer |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed | 0/0 | 44.85 | 99.23 | 75.12 | 44.89 | 31.15 | 99.77 | 76.32 |
| Radius | 27/60 | 50.20 | 94.09 | 70.60 | 48.97 | 36.54 | 87.40 | 72.16 |
| Wiring | 44/240 | 48.82 | 99.39 | 75.10 | 44.65 | 30.77 | 99.87 | 76.28 |
| Random | 41/240 | 52.20 | 95.72 | 72.47 | 48.90 | 35.42 | 92.80 | 74.10 |
| Joint | 68/240 | 52.94 | 95.56 | 71.85 | 48.23 | 35.77 | 89.32 | 73.12 |

Joint minus random transfer averaged −0.98 percentage points (10 wins,
10 losses, worst −7.13, best +7.57). The paired percentile bootstrap
95% interval was [−2.85, +0.92] using 20,000 seed resamples, RNG 447.
Against fixed the gap was −3.19 [−4.56, −1.85], worst −8.26.
Joint selected radius 1.7 eight times and 2.0 twelve times. Radius alone
had the best mean test recall at 7 and 9. No evidence here that optimizing
wiring jointly improves general transfer. The aggregate combines different
chance levels and saturated tasks. Results concern synthetic reservoirs only.

## Reproduction

Same AMD EPYC 9V74 guest, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0,
OpenBLAS 0.3.30 as cycle 3. Four workers, one BLAS thread each.

```sh
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s ascension
python ascension/transfer.py > /tmp/transfer.jsonl
cmp /tmp/transfer.jsonl ascension/transfer.jsonl
python ascension/transfer.py --summary < /tmp/transfer.jsonl
```

16 tests passed. A full repeat matched byte-for-byte locally. Each JSONL
row contains one seed, policy winners, validation correct counts, proposal
logs [code, radius, correct] and test counts in table order (3,5,7,9,XOR).
Next test multi-task selection across several training initializations
with unseen evaluation seeds and an explicit short-memory regression limit.
