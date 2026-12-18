# Conditional activation and delayed hierarchy · Issue 4

**Decision** Retain delayed forwarding as a research control. It improved
recall in this bounded task. The single best method here was a plain
history register. The experiment does not establish a need for recurrent
evolution to solve direct recall. No change to Qwen or production.

## Two experiments on Oracle ARM64

[Initial protocol](https://github.com/danielbenevides-ops/NOEMA/issues/4#issuecomment-7817546918)
and [follow-up](https://github.com/danielbenevides-ops/NOEMA/issues/4#issuecomment-7817595179).
Each seed initializes three 32-unit recurrent levels with source vectors
normalized to L2 norm 1.4, independent of spectral radius. A fast level
updates on every four-class symbol. A child normally applies tanh to its
parent drive plus its own recurrent projection. On a skipped tick, retain
the old child state and avoid the projection. Levels reset per sequence.

Immediate children see their committed parent at the current time. In the
follow-up the middle sees the fast state two steps back and the last level
sees the middle four steps back, with zero padding. A new bypass rule
copies this delayed input without recurrence or tanh. Two bypasses therefore
expose fast features at times t, t−2 and t−6. This task-specific inductive
bias makes the long targets easier. In the code earlier outputs provide
history. A streaming implementation could use ring buffers.

The methods follow [cycle 5](MULTISCALE.md) ridge scoring and archived
local search from [module search](MODULES.md). Use a new standalone C++
implementation because the VM interpreter lacks NumPy. Generate independent
train, validation and test segments of 768, 768 and 1536 symbols from the
same seeded mt19937 stream. Keep weights fixed per seed. Fit ridge with
penalty one for recall at delays 3, 5, 7 and 9, dropping the first d inputs
for delay d. Test data are created after both searches. No test rollback.

## Selection and cost

Encode middle and last rules as radix × middle + last. Rules 0–3 update
every 1, 2, 4 or 8 steps. Rule 4 updates at the start and on symbol changes.
Radix 5 gives 25 genomes. The delayed experiment adds rule 5 (bypass),
giving 36 genomes. Start at 0. Score six distinct proposals per search.
Local search changes one rule from the highest-scoring available parent.
Random draws uniformly without replacement. RNG seeds add 2000 or 3000,
respectively. Cache shared scores. Ties preserve the earliest incumbent.

Reject losses greater than one percentage point on either short validation
task (3,5) compared with the always-active layout in the same experiment.
Maximize mean accuracy in percent at 7 and 9 minus 5 times the fraction
of active recurrent blocks. This proxy excludes coupling, copying, gates,
tanh and readout. Each active block costs 1024 recurrent multiply-accumulates
(MACs). Full compute is 3072 per symbol. Latency is independently measured.

## Held-out results

Mean accuracy percentages over 12 seeds. Long is the mean of recall 7 and
9. Failures count short-task regressions beyond one point. MAC is percent
of full recurrent MACs. Times are median and maximum microseconds per
1536-symbol state trace across five shuffled rounds per seed. Each timed
run includes routing, state updates and output writes. Exclude fitting,
search, scoring and comparisons. Warm and check before timing.

| Immediate, seeds 1200–1211 | Lag 3 | Lag 5 | Long | Failures | MAC % | Median | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Always active | 90.26 | 72.94 | 50.29 | 0 | 100 | 2531 | 2579 |
| Periods 2,4 | 84.31 | 63.43 | 44.54 | 12 | 58.33 | 1495 | 1541 |
| Both on change | 81.32 | 57.44 | 37.56 | 12 | 83.06 | 2113 | 2483 |
| Local | 90.27 | 72.86 | 50.35 | 0 | 98.61 | 2530.5 | 2677 |
| Random | 90.26 | 72.94 | 50.29 | 0 | 100 | 2532.5 | 2562 |

Local blocked 70 of 72 proposals and accepted one strict improvement.
Random blocked all 72. Slower clocks alone hurt accuracy.

| Delayed, seeds 1300–1311 | Lag 3 | Lag 5 | Long | Failures | MAC % | Median | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Always active | 96.65 | 83.00 | 76.41 | 0 | 100 | 2542.5 | 2649 |
| Periods 2,4 | 86.75 | 67.50 | 49.91 | 12 | 58.33 | 1502.5 | 1549 |
| Both bypass | 99.65 | 88.41 | 88.69 | 1 | 33.33 | 869 | 905 |
| Local | 98.38 | 84.91 | 81.64 | 0 | 75 | 1720.5 | 2584 |
| Random | 97.39 | 85.46 | 80.26 | 0 | 83.33 | 2531.5 | 2572 |
| Immediate always active | 90.85 | 71.82 | 48.92 | 12 | 100 | 2599 | 2638 |
| 24-symbol one-hot register | 100 | 100 | 100 | 0 | 0 | 44.5 | 77 |

Compare delays within the second table, which shares weights and symbols.
Local blocked 59/72 and accepted nine replacements, ending away from
baseline in seven seeds. Random blocked 63/72 and accepted five. Local
won five, tied three and lost four long-recall comparisons against random
(worst −17.80 points). Relative to always active, paired median speed ratios
were 1.475 for local and 2.928 for double bypass. Local never beat double
bypass on long recall. The register stores 24 four-way symbols in 96 floats
and uses the same fitted readout. Its zero recurrent MACs still incur copies.
Reranking the 48 frozen pools without the cost penalty changed no winners.
This does not test whether the penalty changed proposal order. No causal
benefit of cost weighting established. Next evaluate unseen delays and
nonlinear targets with explicit history and equal-cost controls.

## Reproduction and checks

Oracle aarch64 guest, Ubuntu GCC 15.2.0, shared host, single process.
In a disposable folder with clock.cpp, clock_model.hpp, recall.hpp and Clock.lean run

```sh
g++ -std=c++17 -O3 -ffp-contract=off -Wall -Wextra -Werror clock.cpp -o clock
./clock > clock.csv
./clock --delayed >> clock.csv
/opt/noema/lean/bin/lean Clock.lean
```

From repository root on the NumPy-equipped development machine:

```sh
export OPENBLAS_NUM_THREADS=1
python ascension/clock_summary.py
python ascension/check_recall.py
python -m unittest discover -s ascension
```

V rows contain seed then genome:active:correct3:correct5:correct7:correct9.
P rows list local then random trajectories including 0. T rows store seed,
table row (zero-based), selected genome, active count and four test counts.
36 and 37 identify the two external controls in the second table. B rows
store seed, round and times in table order. The first pilot before adding
delays is in clock_pilot.csv. Both final cohorts matched local x86_64
non-timing records. The independent NumPy solver matched 96/96 counts
and 34 local tests passed. A compile-time typo during the extension was
fixed before VM measurement.

Every tested recurrent trace agreed with forced evaluation followed by
masking or bypass. Lean 4.12 verified four axiom-free pure hold and cost
lemmas plus delay composition (axioms in clock-lean.txt). These do not
prove the C++ implementation or equality to always-active behavior.
