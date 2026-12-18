# Evolving module boundaries

**Decision** Keep the 96-unit reference. Local splitting and merging failed
to beat random search on any held-out long-memory comparison.

## Design

Partition 96 recurrent units into contiguous modules by placing any subset of
three cuts (24, 48, 72). The eight ordered layouts have 1–4 modules. Each
module of width d uses six equal octahedral groups, row normalization and
radius 1.4 via the cycle 3 implementation. It has 4d/6 inputs per unit, so
total allowed coefficients equal the sum of 2d²/3 across modules. This
varies capacity from 1536 to 6144 at the same hidden width. The single
module reproduces the previous fixed matrix exactly. No claim of behavioral
equivalence between layouts.

Start at one module. Local evolution toggles one cut at a time, choosing
uniformly among unvisited neighbors of the best archived layout with a
remaining move. Random search draws uniformly without replacement. Both
evaluate four proposals beyond the initial layout per round and keep the
earliest highest score. Apply the [cycle 5](MULTISCALE.md) score, maximizing
mean recall at lags 7 and 9 subject to at most one point lost on each
short task against fixed, averaged over two validation initializations.

For round i=0..15, use seeds 900+i and 1000+i (1024 symbols each for train
and validation), then seed 1100+i (fresh weights, 2048 symbols each for
train and test). Refit task readouts. Task order in the JSONL records is
recall 3, 5, 7, 9, delayed XOR. Raw correct counts exclude the first lag
symbols (three for XOR). The validation map and proposal logs use zero-based
indices into SPACE in module_search.py. Each selection sees only its own
history. Identical scores are cached across selectors.

## Test results

| Policy | Recall 3 | Recall 5 | Recall 7 | Recall 9 | XOR | Long mean | Short failures |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed 96 | 99.39 | 77.82 | 46.27 | 31.36 | 99.76 | 38.82 | 0/16 |
| Fixed 48+48 | 99.47 | 77.31 | 45.48 | 31.50 | 99.78 | 38.49 | 7/16 |
| Local | 99.37 | 76.62 | 45.04 | 31.19 | 99.68 | 38.11 | 6/16 |
| Random | 99.49 | 78.29 | 46.04 | 31.40 | 99.70 | 38.72 | 4/16 |

Mean accuracy in percent. Short failures count test rounds exceeding the
validation loss bound. Local and random respectively blocked 23 and 24
of 64 proposals, replaced the incumbent 19 and 16 times, and ended away
from fixed 12 and 10 times. Local selected 96 four times, 48+48 six times,
72+24 three times and 48+24+24 three times. Against random the local long
mean difference was −0.61 points, with ten ties, six losses and a worst
deficit of 2.67 points. Against fixed it was −0.70 points, with five wins,
four ties and worst deficit 3.99 points. This small synthetic experiment
does not measure Qwen quality or kernel speed. A follow-up could enumerate
all eight layouts to quantify the search budget effect.

## Reproduction

Local x86_64 guest and Python dependencies as in [cycle 5](MULTISCALE.md),
four workers. Full repeat matched locally and both module tests passed.

```sh
export OPENBLAS_NUM_THREADS=1
python ascension/module_search.py > /tmp/module-repeat6
cmp /tmp/module-repeat6 ascension/module_results.jsonl
python ascension/module_search.py --summary < /tmp/module-repeat6
python -m unittest discover -s ascension -p test_module_search.py
```
