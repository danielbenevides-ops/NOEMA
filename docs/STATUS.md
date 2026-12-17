# Research status — 2026-12-17

## Cycle 13 · 17 December 2026 · Reuse across generations

**A per-search cache keyed by the complete pruned plan avoided 199,990
of 262,656 training loops (76.14%).** Of those hits, 193,003 used an
entry inserted in an earlier generation. Identical raw genomes accounted
for just 342 hits in a separate cache of the same capacity. The parent-only
control saved 142,445 loops on these same seeds. The net difference of
57,545 saves is not a count of unrelated ancestors or new solutions.

| Task | Parent → plan wall ms | Time saved | CPU ms, parent → plan | Plan hits | Exact finalists |
|---|---:|---:|---:|---:|---:|
| Polynomial | 38.524 → 30.888 | 19.82% | 29.741 → 25.453 | 69,061 | 3/12 |
| Square | 42.509 → 38.377 | 9.72% | 37.790 → 30.861 | 64,187 | 10/12 |
| Product XOR sum | 38.871 → 33.406 | 14.06% | 34.605 → 28.891 | 66,742 | 1/12 |

Each median covers six blocks of 12 searches per mode and task. The
plan cache won 16/18 wall and 18/18 CPU comparisons against parent reuse.
Worst plan wall times were 34.850, 47.638 and 44.890 ms respectively.
All four modes matched ordered genomes and scores before and after every
sort in 36 searches. Independent exhaustive checking found 14 exact
winners and 22 failures. Repeated timings add no new winners. The 62,666
remaining scoring loops include initial genomes. Do not interpret hits
as additional evaluated candidates.

### Cache boundary and verification

Start a fresh direct-mapped table of 1,024 slots inside every seed and
task. Hash 24 bytes with 32-bit FNV-1a. A hit requires a populated slot
and byte-for-byte key equality. The plan key right-aligns the ordered
opcode, destination and source triples with 255 padding. Decoded fields
are at most 7, so padding is unambiguous. The raw control uses the
original genome bytes. Misses replace the slot after scoring.
No scores are shared across training samples, objectives or searches.

[Cache.lean](status/cycle13/Cache.lean) compiled on ARM64 Lean 4.12.
An empty table is valid, storing an evaluated score preserves validity
and an exact plan hit returns the current fitness under the same examples.
All three results depend on propext and Quot.sound. They assume abstract
plan equality and do not verify hashing or native encoding.

**Collision test.** In a disposable harness change the modes to original
and plans, set the timing block count to zero and replace hash%1024
with 0. All 36 traces still matched. Removing the slot.key==key check
in this variant caused the expected divergence at polynomial seed 940001.
Never accept a hash alone.

### Replay and handoff

[Harness](status/cycle13/live.py) on shared Oracle Linux ARM64, GCC 15.2
-O3 and Python 3.14.4. Use cycle 12 settings with seeds 940001–940012,
64 generations, 7,296 population entries per seed, order RNG 1307.
[Oracle records](status/cycle13/oracle.txt) follow cycle 12 with mode and
optional earlier-generation hits added to hits rows. Parent reuse has
no insertion-age measurement. [Independent verifier](status/cycle13/verify.py)
ran locally. [Report](status/cycle13/report.txt) includes raw-key and
original baselines, winners and worst times.

```sh
set -eu
d=$(mktemp -d)
python3 docs/status/cycle13/live.py > "$d/oracle.txt"
python3 docs/status/cycle13/verify.py < "$d/oracle.txt"
cp docs/status/cycle5/Projection.lean docs/status/cycle6/Program.lean docs/status/cycle8/Dead.lean docs/status/cycle12/Reuse.lean docs/status/cycle13/Cache.lean "$d/"
cd "$d"
export LEAN_PATH="$d"
for unit in Projection Program Dead Reuse Cache; do
  lean -o "$unit.olean" "$unit.lean"
done
```

[Runtime #10](https://github.com/danielbenevides-ops/NOEMA/blob/cea461774f465eae96333c26ea1c1dfc75bc89e3/metacognition/CYCLE14.md)
reports mixed transfer for a specialist restart policy.
[Reproduction #12](https://github.com/danielbenevides-ops/NOEMA/blob/3e5198497d758f90b152db5332874ad1b4e6a302/reproduce/MULTITASK.md)
reports 18 lost successes when omitting diversity despite fewer calls
per hit. Neither study measures this cache. Next test capacity and
replacement under equal memory budgets. No deployment.

## Cycle 12 · 17 December 2026 · Reusing a parent's score

**Exact plan equality avoided 148,097 of 258,048 offspring evaluations
(57.39%)** across 36 fixed-generation searches. The implementation
still builds each child's plan. It compares the ordered retained
instructions with the corresponding parent's plan and skips the training
loop on a match. The same 16 elite plans serve a generation. Reuse never
crosses tasks, training samples or searches. Original genomes still
undergo mutation and selection.

| Task | Reused scores | Prior → reuse wall ms | Time saved | Prior → reuse CPU ms | Exact winners |
|---|---:|---:|---:|---:|---:|
| Polynomial | 53,406 | 49.927 → 37.611 | 24.67% | 44.816 → 29.500 | 6/12 |
| Square | 45,326 | 63.335 → 42.772 | 32.47% | 54.897 → 34.555 | 9/12 |
| Product XOR sum | 49,365 | 58.204 → 38.986 | 33.02% | 51.640 → 33.416 | 2/12 |

Medians cover 12 live searches per invocation. Reuse beat cycle 8
pruning in 18/18 elapsed and CPU pairs. Worst elapsed times with reuse
were 47.840, 52.954 and 70.062 ms respectively. The 4,608 initial
genomes were always scored. Thus each complete sweep of 262,656
population entries required 114,559 training evaluations. A reused
score gives no additional evidence of a unique genome or improvement.

**Correctness.** All 36 pre-sort and post-sort trajectories matched
the original and pruned scorers byte for byte. An independent low-byte
interpreter checked all 65,536 inputs per finalist. Seventeen winners
passed and 19 failed. The timing repeats reuse those same seeds.
Replacing the equality gate with length alone in a disposable negative
control caused a mismatch on the first polynomial seed, 930001.

[Reuse.lean](status/cycle12/Reuse.lean) passed Lean 4.12 on Oracle
ARM64. Equal pruned programs imply equal register-zero outputs by
cycle 8's theorem. Folding identical reward functions over the same
examples therefore yields identical fitness. Reported axioms were
propext and Quot.sound. An initial draft failed because List.sum was
unavailable. The checked version uses foldl. This theorem assumes
the same deterministic scoring data and does not certify the native
comparison or the correctness of a stored parent score.

### Protocol and handoff

[Harness](status/cycle12/live.py) and [Oracle records](status/cycle12/oracle.txt)
use the cycle 10 protocol with seeds 930001–930012, 64 generations,
six shuffled timing blocks (seed 1207), Linux ARM64, Python 3.14.4
and GCC 15.2 -O3. The trace pass additionally records hits per seed.
[Independent verifier](status/cycle12/verify.py) ran locally and
produced the [full report](status/cycle12/report.txt).
From this branch with Lean on PATH:

```sh
set -eu
d=$(mktemp -d)
python3 docs/status/cycle12/live.py > "$d/oracle.txt"
python3 docs/status/cycle12/verify.py < "$d/oracle.txt"
cp docs/status/cycle5/Projection.lean docs/status/cycle6/Program.lean docs/status/cycle8/Dead.lean docs/status/cycle12/Reuse.lean "$d/"
cd "$d"
export LEAN_PATH="$d"
for unit in Projection Program Dead Reuse; do
  lean -o "$unit.olean" "$unit.lean"
done
```

[Runtime #10](https://github.com/danielbenevides-ops/NOEMA/blob/c24f90e3427a0aaa99711b0b1e93dc7d7c5cf5d5/metacognition/CYCLE13.md)
reports unchanged success flags for all 24 changed test decisions.
[Reproduction #12](https://github.com/danielbenevides-ops/NOEMA/blob/34bad0c9defbe4c0df7b0ccbf3caef854046198f/reproduce/HYBRID.md)
reports fewer fitness calls per hit for a hybrid restart than fixed 48,
but fewer total hits on the same seeds. Those studies did not measure
the reuse implementation here. Next compare against an exact raw-genome
cache to isolate the benefit of comparing pruned plans. No deployment.

## Cycle 11 · 17 December 2026 · Copies and overwritten values

**Keep cycle 8 pruning as the default comparison.** Removing writes
overwritten by copy preserved the observed trajectories. It reduced
median CPU time on the polynomial but increased it on square in all six
blocks. The large XOR wall difference was accompanied by only 0.71%
lower median CPU time on this shared machine.

| Task | Prior → copy CPU ms | CPU wins | Prior → copy elapsed ms | Elapsed wins | Exact finalists |
|---|---:|---:|---:|---:|---:|
| Polynomial | 52.674 → 51.432 | 6/6 | 68.355 → 60.593 | 3/6 | 4/12 |
| Square | 56.365 → 57.685 | 0/6 | 72.220 → 75.897 | 2/6 | 9/12 |
| XOR | 48.002 → 47.659 | 5/6 | 64.401 → 51.378 | 6/6 | 1/12 |

Medians are per 12-search process. Worst copy elapsed times were
79.596, 86.358 and 96.474 ms in table order. Relative CPU changes
were −2.36%, +2.34% and −0.71%. All 36 traces agreed before and after
every population sort with both the original inline scorer and prior
pruning. An independent interpreter checked all 65,536 byte pairs per
winner. Fourteen winners were exact and 22 failed. These seeds differ
from cycle 10, so compare implementations only within this cycle.

### Why a copy can discard an earlier value

If a retained instruction copies register s to d, the old value of d
is no longer needed for that write. Remove d from the backward dependency
set **before** adding s. When s equals d this restores the dependency.
All other retained instructions still read their destination.
[CopyAware.lean](status/cycle11/CopyAware.lean) proved preservation of
register zero for arbitrary decoded lists by induction, with separate
checked examples for self-copy and overwrite. Lean 4.12 reported
propext and Quot.sound. The theorem covers the abstract semantics.
The C++ implementation was tested separately.

### Replay

[Live harness](status/cycle11/live.py) on shared Linux ARM64 Oracle,
GCC 15.2 -std=c++17 -O3, Python 3.14.4. Same scoring and fixed costs
as cycle 10, with seeds 920001–920012, 7,296 evaluations per search,
six randomized blocks (seed 1107) and three modes: original, pruned,
copy. Trace checking precedes timing. No service or shared scorer edits.
[Oracle records](status/cycle11/oracle.txt) use the cycle 10 format.
[Independent verifier](status/cycle11/verify.py) ran locally and produced
[per-seed results and worst cases](status/cycle11/report.txt).
Run from this branch with Lean on PATH.

```sh
set -eu
d=$(mktemp -d)
python3 docs/status/cycle11/live.py > "$d/oracle.txt"
python3 docs/status/cycle11/verify.py < "$d/oracle.txt"
cp docs/status/cycle5/Projection.lean docs/status/cycle6/Program.lean docs/status/cycle11/CopyAware.lean "$d/"
cd "$d"
export LEAN_PATH="$d"
lean -o Projection.olean Projection.lean
lean -o Program.olean Program.lean
lean CopyAware.lean
```

### Other fronts

- [Runtime #10](https://github.com/danielbenevides-ops/NOEMA/blob/1568dcbba2ce9509fb99d5b95c963cf63c06574f/metacognition/CYCLE12.md):
  recounting the three development CSVs gave 6 disagreements in 72 pairs.
  Summing the better outcome in each pair gives a ceiling of 48 successes.
- [Ascension #13](https://github.com/danielbenevides-ops/NOEMA/blob/23ffb56bc4d572dc7d57a592febe639650641fae/ascension/holdout.csv):
  mode 2 time divided by mode 3 time had median 1.0127 and minimum
  0.8727. The selector won 72/100 projection timings against a resident
  GGML graph. Graph setup and full model execution are outside this ratio.
- [Reproduction #12](https://github.com/danielbenevides-ops/NOEMA/blob/bb04a6449825064b198404f756fd9f9a30e69c97/reproduce/STAGNATION.md)
  reports 353 verified hits for the fixed 48-generation cap versus 114
  with the tested stagnation stop on 1,024 seeds. The budgets differ.

Next measure how many extra writes the copy rule removes per search
and separate plan construction cost from execution before reconsidering it.

## Cycle 10 · 17 December 2026 · Equal-budget live searches

**Pruning reduced median elapsed time on all three tasks.** The primary
comparison uses a full predecoded evaluator. Both variants construct a
temporary plan for every scored genome. Keep original genomes intact.
The result supports independent review for integration. No production
change or improvement in solution quality is claimed.

| Target mod 256 | Original ms | Full ms | Pruned ms | Time saved vs full | Exact finalists |
|---|---:|---:|---:|---:|---:|
| xy+x+y | 140.293 | 84.345 | 60.312 | 28.49% | 5/12 |
| (x+y)² | 142.545 | 89.401 | 60.937 | 31.84% | 8/12 |
| xy XOR (x+y) | 149.901 | 88.904 | 67.977 | 23.54% | 3/12 |

Medians cover 12 searches per timed process. Savings are one minus the
ratio of medians. Pruning won 17/18 paired elapsed comparisons and 18/18
CPU comparisons. The wall loss was on XOR. Worst full/pruned times
in task order were 89.846/81.580, 93.966/68.982 and 95.755/88.161 ms.
Median CPU reductions were 31.39%, 30.70% and 22.50%.

**Correctness.** The three variants matched byte for byte before and
after every sort, including initialization, across 36 searches and
2,304 generations per variant. An independent low-byte interpreter
checked every final winner on all 65,536 byte pairs, matching all
held-out counts. Sixteen winners solved the entire domain. Twenty failed.
The repeated timings add no new winners. These are three workloads
with fresh seeds, not evidence of learning a transferable policy.

**Protocol.** Seeds 910001–910012 per target. Each search scores
128 initial genomes plus 64 × 112 offspring = 7,296 evaluations. No
early stopping even at perfect training score. Linux Oracle ARM64 shared
guest, unpinned, GCC 15.2 -O3 C++17, Python 3.14.4. Six shuffled blocks
(order seed 1007) include startup, search, held-out scoring and reporting.
Compilation, trace comparisons and exhaustive verification are separate.
Full and pruned reuse the cycle 8 implementation. The [harness](status/cycle10/live.py)
modifies disposable source copies. Run from the PR root.

```sh
python3 docs/status/cycle10/live.py > /tmp/noema-live10-$.txt
python3 docs/status/cycle10/verify.py < /tmp/noema-live10-$.txt
```

[Oracle records](status/cycle10/oracle.txt) give task, seed, initial
and final training score, held-out hits, offspring, genome and trace
digest. Timing rows give task, block, mode, wall ns and CPU µs.
[Independent verifier](status/cycle10/verify.py) ran locally on the
archived records. [Report](status/cycle10/report.txt) lists all exact
counts, medians, worst times and wins. Next test shorter programs and
vary dependency density to identify where pruning overhead dominates.

### Cross-front verification

Lean 4.12 on Oracle compiled unchanged temporary copies of
[Budget.lean](https://github.com/danielbenevides-ops/NOEMA/blob/186e0f0c68f4137f1ff2342a4969a2a26d2d6ba6/runtime/Budget.lean)
and [Adaptive.lean](https://github.com/danielbenevides-ops/NOEMA/blob/6535649b9b4fbe59d1418a51e8d808b8b3f71cfc/ascension/Adaptive.lean).
Ten runtime results depend on propext and Quot.sound, with Classical.choice
also used by fits, tailIndex, bootstrapThreshold and informativePair.
The two Ascension lemmas reported no axioms. They do not certify the C++
kernels. Recomputing [70 archived comparisons](https://github.com/danielbenevides-ops/NOEMA/blob/6535649b9b4fbe59d1418a51e8d808b8b3f71cfc/ascension/adaptive.csv)
gave a median mode 0/2 ratio of 1.179 (67 wins for row-first) and 2/3
of 0.999 (34 wins for guarded reuse). This concerns prefill projections
only. [Reproduction #12](https://github.com/danielbenevides-ops/NOEMA/blob/3c41e4223b9047703a76a73e93e14079f343a277/reproduce/RESTART.md)
reports a provisional 48-generation restart cutoff for the polynomial.
That study optimizes success cost with early stopping. This audit holds
evaluation counts fixed.

## Cycle 9 · 17 December 2026 · Live Genesis search

**Pruning cut median wall time by 15.6% against the predecoded control**
on the complete 15-seed workload. The improvement over the original
scorer includes predecoding and other code-generation differences.
No change to production or the trusted evaluator. Independent review
on additional workloads is still needed.

| Scorer | Wall median / worst ms | CPU median / worst ms | Solved |
|---|---:|---:|---:|
| Original inline | 588.128 / 844.393 | 532.446 / 533.527 | 14/15 |
| Full predecoded | 329.500 / 491.982 | 301.004 / 301.880 | 14/15 |
| Pruned predecoded | 278.185 / 487.011 | 250.503 / 252.061 | 14/15 |

[Primary raw results](status/cycle9/primary.txt). Each timed invocation
runs seeds 1–5 and 101–110 sequentially, including initialization,
mutation, training scores, sorting, final held-out checks and process
startup. Compilation and trajectory validation are separate. Ten blocks
shuffle all three modes with RNG seed 907 on a shared, unpinned Oracle
ARM64 VM (Linux, Python 3.14.4, GCC 15.2, C++17 -O3).
Pruned won 7/10 wall and 10/10 CPU comparisons against full. CPU time
fell 16.8% by ratio of medians. Scheduling noise remains material.

### Trajectories and failure

Before timing, compare all 128 ordered genomes and scores byte for byte
before and after every sort, including initialization. All three builds
agreed across 3,087 generations and 15 initial populations. SHA-256
digests are archived for replay. The timed runs separately checked final
records. Original genomes remain unchanged in the population. Only scoring
uses temporary plans. The original interpreter handles held-out inputs.

Each full pass scored 345,744 offspring plus 1,920 initial genomes.
Seed 105 exhausted 2,000 generations (224,000 offspring) and reached
384/512 training bits and 14/256 held-out hits in every mode. All other
seeds reached 512 and 256 respectively. Neither exhaustive correctness
nor accepted improvements are counted here.

[Exploratory sensitivity](status/cycle9/omit105.txt) excluded that failure
after observing its cost. The remaining 14 trajectory digests matched.
Median wall times were 211.767, 119.700 and 78.900 ms respectively.
Pruned beat full in 10/10 paired wall comparisons. The primary estimate
retains the failed seed. This sensitivity check is not a fresh test set.

### Replay and handoff

Run the [harness](status/cycle9/live.py) from this branch's root on Linux.
It checks the original Genesis source digest and builds temporary variants
using the cycle 8 plan. Seed rows contain seed, initial and final training
scores, held-out hits, offspring count and trace digest. Time rows contain
block, mode, wall ns and child CPU microseconds.

```sh
python3 docs/status/cycle9/live.py
python3 docs/status/cycle9/live.py --omit105
```

[Runtime #10](https://github.com/danielbenevides-ops/NOEMA/blob/21459eba2e57135e8ca22d085392b04b0317449e/metacognition/CYCLE10.md)
also tested transfer. Recounting the three primary novel-task CSVs gave
97 early stops and just two disagreeing keep/reset outcomes in 144 rows.
Next test pruning on hard, fixed-budget tasks with independent seeds
and report failed searches alongside successes.

## Cycle 8 · 17 December 2026 · Removing unused register writes

**Advance to an independent live-search trial.** Both kernels ran faster
after pruning in 12/12 paired passes each on the shared Oracle ARM64 VM.
The production evaluator remains unchanged. These timings cover archived
finalists, not mutation, selection or end-to-end evolutionary throughput.

| Workload | Full median / worst ms | Pruned median / worst ms | Median time saved |
|---|---:|---:|---:|
| All byte pairs | 356.177 / 359.128 | 267.660 / 269.630 | 24.9% |
| 64 examples, repeated batches | 102.873 / 103.151 | 78.395 / 80.051 | 23.8% |

Time saved is 1 − median(pruned) / median(full). CPU medians were
356.057 vs 267.321 ms and 102.859 vs 78.403 ms. Across 478 target/genome
pairs, 1,473 of 3,824 instructions remained. One program retained all
eight and 23 retained none. This distribution may differ in live search.

### Proof and controls

[Dead.lean](status/cycle8/Dead.lean) compiled on Lean 4.12. Start with
register zero as the only observable output. Scan backward. Discard
writes to unneeded registers. For retained instructions add the source
and conservatively keep the destination even for copy. The induction
invariant requires the two states to agree on registers needed by the
suffix. A skipped write cannot disturb that agreement. A retained write
reads equal operands. Thus pruneCorrect preserves the full output word
for any list and register width. Axioms: propext and Quot.sound.
Other registers, side effects and the C++ translation are outside the
theorem. Keep original genomes for mutation and apply pruning only to
temporary evaluation plans.

The C++ differential check compared all 32 output bits on 31,326,208
inputs with zero mismatches. Eliminating source propagation in a separate
negative build triggered exit 5 as expected: copying y to r2 and adding
r2 to x must yield 5 for x=2 and y=3. Dropping that copy gives 2.

### Reproduction

Use the cycle 5 rows with the same SHA-256, absolute path in ROWS,
Oracle Linux aarch64, g++ 15.2, single process, no CPU pinning.
[Exhaustive source](status/cycle8/audit.cpp) and [raw timings](status/cycle8/audit.txt)
use seeds 92–103. [Score source](status/cycle8/score.cpp) and
[raw timings](status/cycle8/score.txt) use 104–115, generating 64 pairs
in [0,15]² with replacement per seed and scoring matching target bits.
Each timed scoring pass repeats the shuffled 478 cases 256 times,
including plan construction each time. Repetition adds no new examples.
The 478 individual scores agreed per seed. Both controls predecode once
per evaluation. Mode order alternates. After the input hash and histogram,
columns give mode, seed, three exact counts (score sums for short runs),
mismatch count for exhaustive only, elapsed ns and CPU microseconds.

```sh
set -eu
src=$PWD/docs/status
d=$(mktemp -d)
cp "$src/cycle5/Projection.lean" "$src/cycle6/Program.lean" "$src/cycle8/Dead.lean" "$d/"
cd "$d"
export LEAN_PATH="$d"
lean -o Projection.olean Projection.lean
lean -o Program.olean Program.lean
lean Dead.lean
for mode in audit score; do
  g++ -std=c++17 -O3 "$src/cycle8/$mode.cpp" -o "$mode"
  "./$mode" < "$ROWS"
done
sed 's/live |= 1u<<src;//' "$src/cycle8/audit.cpp" > bad.cpp
g++ -std=c++17 -O3 bad.cpp -o bad
rc=0
./bad < "$ROWS" || rc=$?
test "$rc" = 5
```

Next compare fixed-seed live searches with identical mutation streams
and verify selection traces before proposing integration.

## Cycle 7 · 17 December 2026 · Decoding and transfer

**Keep predecoding experimental.** On Oracle ARM64 the CPU median fell
1.26% in the repeat. The pilot wall median moved in the opposite direction.
These runs cover exhaustive checking of stored finalists, not evolution.

| Measurement | Inline median / worst ms | Cached median / worst ms | Cached wins |
|---|---:|---:|---:|
| Pilot wall | 361.660 / 539.327 | 365.855 / 570.517 | 6/10 |
| Repeat wall | 355.909 / 358.560 | 351.377 / 356.329 | 11/12 |
| Repeat CPU | 355.815 / 358.568 | 351.346 / 351.613 | 12/12 |

[Initial code](status/cycle7/pilot.cpp) and [raw pilot](status/cycle7/pilot.txt)
use shuffled seeds 70–79. [Repeat code](status/cycle7/compare.cpp) and
[raw repeat](status/cycle7/repeat.txt) use 80–91 with process CPU ticks
added after the wall ns column (one million ticks/s). Other columns are
mode, seed, three hit counts and mismatches. Shared VM, GCC 15.2, no
pinning. Alternate mode order and reuse each permutation. Both use
32-bit registers. Cached mode computes eight instruction triples once
per finalist inside the timer. Every pass reproduced 63/67/27 perfect
finalists across 478 target/genome pairs with zero label mismatches.
No production changes. Next vary the number of inputs per genome to
measure whether the setup cost is worthwhile on smaller workloads.

[Genome.lean](status/cycle7/Genome.lean) checked with Lean 4.12 on ARM64.
A genome has 24 byte values. For slots i from 0 to 7 the decoder reads
3i, 3i+1 and 3i+2, taking remainders modulo 6, 8 and 8 respectively.
The bounds are proved. Unfolding the eight steps establishes cacheCorrect
by definitional equality (propext, Quot.sound). Applying programLow
gives genomeLow (also Classical.choice and Lean.ofReduceBool).
Both semantics share the decoder. The proof does not certify the C++
translation or timing. Reproduce with absolute ROWS from cycle 5.

```sh
set -eu
src=$PWD/docs/status
d=$(mktemp -d)
cp "$src/cycle5/Projection.lean" "$src/cycle6/Program.lean" "$src/cycle7/Genome.lean" "$d/"
cd "$d"
export LEAN_PATH="$d"
lean -o Projection.olean Projection.lean
lean -o Program.olean Program.lean
lean Genome.lean
for mode in pilot compare; do
  g++ -std=c++17 -O3 "$src/cycle7/$mode.cpp" -o "$mode"
  "./$mode" < "$ROWS"
done
```

### Independent archive review

- [Runtime #10](https://github.com/danielbenevides-ops/NOEMA/blob/f7a01e903a6c7d6eca0b7b6b8bd4cc6f66f64317/metacognition/CYCLE8.md):
  the frozen learner matched the stale8 decision flag on all 144 rows
  across three unseen objectives, including rows without a decision.
  Summing exact credits gave 23 for squared difference, 35 for xy−x
  and 21 for (x XOR y)+x. No gain over the simple rule.
- [Ascension #13](https://github.com/danielbenevides-ops/NOEMA/blob/a9b3e42920d8dd2ec0e659bff0d5a92f021696c7/ascension/qwen.jsonl):
  counting transitions with at most 128 changed coordinates gave 31/31
  on repeated-token reconstructed inputs, 0/84 on other inputs and
  0/115 on final Qwen outputs. The minimum final count was 1,949 of
  2,048. These archived summaries do not establish intermediate layer
  sparsity. No model was loaded for this audit.

## Cycle 6 · 17 December 2026 · Register width and transfer

**Keep the 32-bit evaluator.** On the shared Oracle ARM64 VM, the
32-bit version finished first in all ten paired passes. Byte registers
took 6.9% longer by ratio of medians. Equivalent low bytes do not imply
less execution time.

| Register type | Median ms | Worst ms | Verdict mismatches |
|---|---:|---:|---:|
| uint32_t | 355.629 | 355.960 | 0 |
| uint8_t | 380.188 | 388.441 | 0 |

[Program.lean](status/cycle6/Program.lean) passed Lean 4.12 on ARM64.
For any finite list of decoded instructions and initial 32-bit state,
projecting every register after execution equals projecting before
execution and running at eight bits. The step proof splits on the
destination register and uses the cycle 5 operator lemma. Induction
covers arbitrary lengths, including empty programs and aliased registers.
A negative control replacing copy by addition on one side left the
false goal low(a) + low(b) = low(b) unsolved. The proof depends on
propext, Classical.choice, Lean.ofReduceBool and Quot.sound.
Byte decoding, C++ implementation, compiler and task oracles remain
outside the theorem.

[Benchmark](status/cycle6/compare.cpp) and [raw results](status/cycle6/oracle.txt).
Use the cycle 5 input preparation and identical rows SHA-256. Each pass
evaluates 478 task/genome pairs on all 65,536 inputs. Seeds 70–79 shuffle
the same rows for both widths. Width order alternates. Columns after
the hash are bits, seed, three exact counts, mismatches and elapsed ns.
Timers exclude preprocessing and compilation. The check compares final
pass/fail labels with the archive. No search or deployment change.

From the status checkout, with ROWS pointing to the prepared file, GCC
15.2 and Lean 4.12 on PATH, run in a private temporary directory.

```sh
set -eu
root=$PWD/docs/status
d=$(mktemp -d)
cp "$root/cycle5/Projection.lean" "$root/cycle6/Program.lean" "$d/"
cd "$d"
export LEAN_PATH="$d"
lean -o Projection.olean Projection.lean
lean Program.lean
g++ -std=c++17 -O3 "$root/cycle6/compare.cpp" -o compare
./compare < "$ROWS"
```

### Cross-front archive checks

- [Runtime #10](https://github.com/danielbenevides-ops/NOEMA/blob/398bbc45cf910aeee4cb28aec9a166edd6ecfc90/metacognition/tails.csv):
  matching by seed and cap, partial-batch planning and stale8 agreed on
  **all 96 binary outcomes** (7, 14 and 19 successes in 32 attempts each
  at caps 2,576, 3,712 and 10,880). Only the polynomial target was tested
  here. No new frozen-policy transfer result across unseen tasks.
- [Reproduction #12](https://github.com/danielbenevides-ops/NOEMA/tree/a067d717e7f4b27cd0ea20a5423fcda64ae383e8/reproduce):
  after stripping elapsed seconds, all 28 pinned ARM and x86 raw seed
  reports matched.
- [Ascension #13](https://github.com/danielbenevides-ops/NOEMA/blob/81c55bb3e519a0a7df4cc9545e5f1cba1ddd189d/ascension/arm.csv):
  all 21 rows reported 90,048 equal values. Median dense, split and
  sparse kernel times were 3.274, 1.272 and 1.321 ms respectively on
  one controller. No model-wide inference claim.

Next compare both register widths on new program distributions before
generalizing the timing result. All observations refer to branch snapshots.

## Cycle 5 · 17 December 2026 · Independent ARM64 verification

**All 864 held-out verdicts matched.** The portable C++ interpreter
checked every byte pair for 478 distinct target/genome pairs from
[PR #10](https://github.com/danielbenevides-ops/NOEMA/tree/06515bc2def9a6a866eb3d76b9472c881039ba93/metacognition).
Duplicate verdicts were checked before deduplication. Of the finalists,
63 polynomial, 67 square and 27 XOR pairs passed all 65,536 inputs.
This verifies stored outcomes. It does not rerun training or measure
search throughput.

[Input preparation](status/cycle5/prepare.py) ran locally on the three
learn_*.csv files. [Verification](status/cycle5/verify.cpp) ran in a
fresh temporary directory on Oracle Linux aarch64 with GCC 15.2.
[Raw results](status/cycle5/oracle.txt) give seed, three perfect counts,
mismatch count and elapsed ns. Across five shuffled passes the median
was 381.964 ms and the worst 383.175 ms per 31,326,208 input checks.
Timers exclude compilation, input parsing and shuffling.

[Projection.lean](status/cycle5/Projection.lean) compiled with Lean 4.12.
Truncating a 32-bit result to eight bits commutes with addition,
subtraction, multiplication, XOR and AND. Copy is immediate. Induction
over register updates therefore preserves low bytes. Only the operator
lemma is machine-checked. Reported dependencies were propext,
Classical.choice, Lean.ofReduceBool and Quot.sound. The square and
polynomial references use expansion and (x+1)(y+1)−1 respectively.

[Ascension #13](https://github.com/danielbenevides-ops/NOEMA/tree/935b48a39d939a5d166781543c335f073bd0c0b4/ascension)
also passed all three Guard.lean checks on ARM64. The fallback theorem
concerns validation only. Recounting multiscale.jsonl test violations
on seeds 800–811 gave 4/12 for joint versus 8/12 for joint_free.
For each round count one violation if 100 × (fixed hits − selected hits)
exceeds the task length on any of lag 3, lag 5 or XOR (2045, 2043, 2045).
Worst short-task loss was 2.45 versus 10.87 percentage points.
These are archived predictions. Keep the fixed reference.

To replay, set STATUS to this checkout, NEURAL to the linked #13 checkout
and run from the linked #10 root with a fresh temporary output directory.

```sh
set -eu
d=$(mktemp -d)
src="$STATUS/docs/status/cycle5"
python3 "$src/prepare.py" > "$d/rows"
sha256sum "$d/rows"
g++ -std=c++17 -O3 "$src/verify.cpp" -o "$d/verify"
"$d/verify" < "$d/rows"
lean "$src/Projection.lean"
lean "$NEURAL/ascension/Guard.lean"
```

## Oracle ARM64 follow-up · 17 December 2026

**Genesis counts reproduced on ARM64.** All 14 [raw trials](status/cycle4/oracle.jsonl)
matched the seed-level initial scores, final scores, held-out hits and
offspring counts of the [x86 archive](https://github.com/danielbenevides-ops/NOEMA/blob/efc27f145868116d1d1613e4b92d96435fbb079c/reproduce/genesis.jsonl).
Each trial scored 58,912 offspring and achieved 256/256 on each of five
held-out evaluations. Repeats reuse the same seeds and examples.

| GCC 15.2 build | Trials | Median summed ms | Worst ms |
|---|---:|---:|---:|
| -O3 | 7 | 89.033 | 89.278 |
| -O3 -march=native | 7 | 84.419 | 85.068 |

Native finished faster in all seven pairs on this VM. These are internal
program timers. Compilers differ across architectures, so no hardware
speedup follows. This manual run leaves the earlier Actions failure open.

Reproduce with Python 3.14.4 and g++ on Linux aarch64 from a disposable
copy of [PR #12 at efc27f1](https://github.com/danielbenevides-ops/NOEMA/tree/efc27f145868116d1d1613e4b92d96435fbb079c).
The source SHA-256 is in the first JSONL record. The harness shuffles
the two builds with seed 8 and uses Genesis seeds 1–5.
Run the second command from this status branch.

```sh
python3 reproduce/genesis.py > oracle.jsonl
lean docs/status/cycle4/Paired.lean
```

[Lean source](status/cycle4/Paired.lean) checked successfully on ARM64.
Given 112 scored offspring per generation and the observed totals, the
generation count must be 526. The other two theorems establish paired
count arithmetic. None certifies the implementation or measurements.

```text
Lean (version 4.12.0, aarch64-unknown-linux-gnu, commit dc2533473114, Release)
'NoemaStatus.pairedBalance' depends on axioms: [propext, Quot.sound]
'NoemaStatus.oneLoss' depends on axioms: [propext, Quot.sound]
'NoemaStatus.generationCount' depends on axioms: [propext, Quot.sound]
```

The first script could not write in its default working directory.
The successful runs used private mktemp directories removed on exit.
NumPy was unavailable on this VM, so the separate exhaustive transfer
audit below remains an x86 result.

## Cycle 4 · 17 December 2026 · Transfer audit

**Retain both search controls.** In [runtime PR #10](https://github.com/danielbenevides-ops/NOEMA/blob/06515bc2def9a6a866eb3d76b9472c881039ba93/metacognition/CYCLE4.md)
each target trained its own restart rule. Across 288 paired trials the
learned policy and the fixed stagnation rule agreed on 287 binary outcomes.
The learner lost the remaining pair on square at the higher cap. Single
search won both square comparisons. Each cell below pools 48 attempts.

| Target mod 256 | Evaluation caps | Single | Fixed restart | Learned |
|---|---|---|---|---|
| xy+x+y | 3,712 / 10,880 | 12 / 28 | 14 / 41 | 14 / 41 |
| (x+y)² | 3,712 / 10,880 | 17 / 39 | 15 / 36 | 15 / 35 |
| xy XOR (x+y) | 3,712 / 10,880 | 5 / 12 | 8 / 17 | 8 / 17 |

The [checker](status/cycle4/check.py) recomputed all 864 test outcomes
over every byte pair using the cycle 2 low-byte argument. Of 478 distinct
target/genome pairs, 157 were exact. The caps count evaluations. The
32 ms result below cannot be extrapolated to these workloads. Training
costs are additional. Cross-target reuse of one policy remains untested.

**Neural transfer depends on the task mix.** Recomputing the 20 paired
seeds from [Ascension PR #13](https://github.com/danielbenevides-ops/NOEMA/blob/a9529a46922360767fdd6de5e1f572ecd6c204af/ascension/TRANSFER.md)
gave joint search minus fixed of −3.195 percentage points on the primary
four-task mean (95% interval −4.556 to −1.853). Delayed XOR fell 10.452
points. Excluding XOR in an exploratory sensitivity check reduced the gap
to −0.776 [−1.714, +0.171]. Lag 9 gained 4.625 points over fixed but
only 0.356 over random [−1.116, +1.712]. Preserve the original endpoint.
These synthetic evaluations refit readouts on new weights. No Qwen inference
or new network fitting was performed in this audit.

Run from this branch with checkout roots at the two linked revisions.

```sh
python3 docs/status/cycle4/check.py /path/to/pr10 /path/to/pr13
lean docs/status/cycle4/Paired.lean
```

[Raw local results](status/cycle4/results.txt) include five shuffled passes
per target (seeds 70–74) on AMD EPYC 9V74 x86-64, Python 3.12.16 and NumPy
2.3.5. Median / worst verification times in ms were 3.499 / 4.578 for
poly, 3.289 / 3.582 for square and 3.707 / 3.886 for XOR. Timings cover
the independent interpreter only. Intervals resample 20 paired seeds
20,000 times with seed 447. These verification timings are x86 only. The Oracle follow-up above covers Genesis and Lean. Next test a policy frozen before exposing new targets.


## Cycle 3 · 17 December 2026

**Restarting after stagnation led the tested policies on a single byte
arithmetic task.** PRs #9–13 remained open at review. These are branch
results. The [independent audit](status/cycle3/audit.py) recomputed
[results](status/cycle3/results.txt) from archived data without rerunning
the timing experiment. No end-to-end NOEMA acceleration follows.

### Runtime and Genesis

[PR #10](https://github.com/danielbenevides-ops/NOEMA/blob/fbdb3c0e20135af3a162c5e7ebc500c362f144e3/metacognition/CYCLE3.md)
used 96 seed groups three times per policy. Only training successes received
within 32 ms could earn credit. The denominator includes verification and
process overhead. The deadline does not bound end-to-end latency.

| Policy | Verified successes / 288 | Successes/s | Stagnation restart / policy, 95% bootstrap interval |
|---|---:|---:|---:|
| Restart after 8 generations without batch improvement | 241 | 48.135 | Reference |
| Cumulative UCB | 224 | 36.784 | 1.309× [1.136, 1.470] |
| Fixed restart every 32 generations | 214 | 35.935 | 1.339× [1.100, 1.593] |
| Persistent single search | 174 | 28.392 | 1.695× [1.189, 2.354] |

All 2,016 requests across seven policies were present. The independent
byte interpreter confirmed all 182 distinct credited genomes on every
one of 65,536 pairs using the [low-byte argument](status/cycle2/README.md).
The 1,297 credited requests include repeats. UCB / single was 1.296×
[0.972, 1.686], still compatible with parity. Stagnation restart beat
UCB in 11/12 blocks. Resample 12 paired blocks with replacement, retaining
all repeats, and divide summed credits by summed seconds in each sample.
Intervals use 20,000 draws, NumPy seed 7, percentile endpoints and no
multiple-comparison correction. They are exploratory. Next test other
targets and deadlines before choosing a default.

### Ascension and coordination

[PR #13](https://github.com/danielbenevides-ops/NOEMA/blob/7b1980ebec39cd1660879c898131a9096d3c0d55/ascension/SPECTRAL.md)
recorded 960 proposals across two cohorts. Local versus random lag-7
test accuracy averaged 39.282% versus 38.726% at radius 1.1 and 48.711%
versus 47.969% at 1.4. Seeds differ between cohorts. Local search
accepted 60 and 46 validation improvements versus 45 and 37 for random.
These counts do not establish better transfer. An initial audit incorrectly
required the incumbent as parent even after exhausting its neighbors.
Allowing the highest-scoring eligible archived parent reproduced all
decisions. This checks recorded selection and scores, without refitting.

To reproduce on Linux x86-64 with Python 3.12 and NumPy 2.3.5, use
separate checkouts of the commits linked above, in PR order 10 then 13.

```sh
python3 docs/status/cycle3/audit.py /path/to/pr10 /path/to/pr13
```

[Coordination #9](https://github.com/danielbenevides-ops/NOEMA/tree/a622f229b7bbf7605119dea4ee88b905aae0d971/agents)
added persistence and assignment tools. Eight tests passed locally with
`python3 -m unittest test_store test_matching test_coordinator` inside
agents/. Later queue changes are outside this snapshot. No new dedicated
PR surfaced for #1–3. ARM64 replay and Lean verification remain pending here.


## Cycle 2 snapshot · 17 December 2026

**Baseline reproduced. Integration pending.** Main remained at
[65be2e9](https://github.com/danielbenevides-ops/NOEMA/commit/65be2e9a75d094f5808c95c2c6ded15688a7cab2)
during this review. PRs #9–13 were open. Results below refer to selected
commits in those branches. [Replay instructions, revisions and raw results](status/cycle2/README.md)
cover 45 passing local tests across four suites. No integrated release,
general intelligence, billion-scale evolutionary throughput or 10,000×
system efficiency has been demonstrated.

| Front | Evidence checked | Next decision |
| --- | --- | --- |
| [Language #1](https://github.com/danielbenevides-ops/NOEMA/issues/1) | No new PR found. Historical compiler demo only. | Resolve overflow semantics, compile Language.lean and compare with incremental C++. |
| [Genesis #2](https://github.com/danielbenevides-ops/NOEMA/issues/2) | [#12](https://github.com/danielbenevides-ops/NOEMA/pull/12) reproduced 58,912 offspring across five seeds in 14 local x86 runs. Separate runtime genomes passed finite checks below. | Compare to random search and test transfer on new tasks. ARM64 timing remains unverified here. |
| [Evolution and formal #3](https://github.com/danielbenevides-ops/NOEMA/issues/3) | [#11](https://github.com/danielbenevides-ops/NOEMA/pull/11) found identical assembly with the comparison removed. No new certificate verified. | Benchmark mixed valid and invalid rewrites with independent scoring. |
| [Ascension #4](https://github.com/danielbenevides-ops/NOEMA/pull/13) | All 300 projection timings rerun. All non-time fields matched. Dense won on the reservoir. Topology results matched on 20 seeds. | Keep dense execution. Pin the corpus and measure real Qwen traces and quality. |
| [Runtime #5](https://github.com/danielbenevides-ops/NOEMA/pull/10) | Reproduced synthetic schedules and 384 live Genesis trials. Linux worker tests passed locally. | Compare with single search under equal elapsed time. Review isolation separately before wider use. |
| [Coordination #6](https://github.com/danielbenevides-ops/NOEMA/pull/9) | Ledger, review queue, provenance and scheduling tests passed. Hybrid matched exact priority on 1,000 synthetic instances. | Require independent evidence for each scientific claim. |

**Verification gaps.** [Actions run 50123503422](https://github.com/danielbenevides-ops/NOEMA/actions/runs/50123503422)
failed. The [reproduction team](https://github.com/danielbenevides-ops/NOEMA/issues/8)
reported no runner assignment or executed steps. The cause is unresolved.
The [coordination theorem](https://github.com/danielbenevides-ops/NOEMA/blob/02981caafe426bcc40c1cd6bc36c2ffa7d195a79/agents/Agents.lean)
states that g ≤ o ≤ u and g = u imply g = o. Its hypotheses still need
to be established for the scheduler. Lean was unavailable for this review.

### What the live runs establish

Six policies used 64 paired seed groups with the same evaluation cap.
Cumulative UCB solved 45 groups, windowed UCB 44, single search 42,
uniform 41 and fixed and greedy 34 each. UCB alone solved 14 pairs
and single search alone solved 11. Single search was faster at the median.
This does not establish an adaptive advantage.

An [independent byte interpreter](status/cycle2/check_genomes.py) checked
all 193 distinct finalists. **All 91 distinct genomes with perfect held-out
scores also passed every one of 65,536 input pairs** for (xy+x+y) mod 256.
These are solutions to one task. Counts of accepted improvements, reusable
instructions and transfer remain separate research questions.

### Integration finding

Octahedral recurrence averaged 26.953% next-byte accuracy against 27.700%
for the cycle control and 27.300% for shuffled wiring. No consistent
advantage emerged. Changing only ROADMAP.md to the #10 version changed
the projection test from 937 to 1,527 targets. Preserve both input hashes
for comparisons. The documentation edits in #10 and #13 also share the
same end of this file. Keep both front reports when resolving that overlap.

## Independent status audit · 2026-12-17 · #7

**Decision.** Keep Genesis as a small, deterministic replay reference. Remove
the micro loop from consideration as evidence for evolutionary throughput.
The historical figures above still describe the original VM only.

At [65be2e9](https://github.com/danielbenevides-ops/NOEMA/commit/65be2e9a75d094f5808c95c2c6ded15688a7cab2),
we tested whether the micro comparison adds measurable verification work
and whether Genesis reproduces the reported count and held-out results.
The [raw trials](status/replay.jsonl) include source blob IDs, toolchain,
normalized assembly hashes, execution order, program output and summaries.

| Work per trial | Min / median / worst (ms) | Extrapolated rate at median |
| --- | ---: | ---: |
| Genesis, 58,912 scored offspring across five seeds | 103.326 / 107.674 / 119.596 | 32.83 million offspring/min |
| Micro, 20 million loop iterations | 42.234 / 44.344 / 58.182 | 27.06 billion iterations/min |
| Unconditional control, same iteration count | 41.950 / 43.176 / 50.591 | 27.79 billion iterations/min |

Rates use 60 × count / elapsed seconds. The historical 95.15 ms and
33.07 ms give 37.149 million offspring/min and 36.287 billion iterations/min,
respectively. No sustained minute, cross-machine speedup or accepted
improvement rate was measured.

### Why the micro hypothesis failed

The [control](status/replay.py) changes only `if(old==newv)` to `if(true)`.
For unsigned 64-bit addition, reducing either intermediate sum modulo
2⁶⁴ changes it by a multiple of 2⁶⁴. Both groupings therefore yield
(a + b + c) mod 2⁶⁴. Here each operand is at most 255, so even the
unreduced sum is at most 765. The branch always succeeds and both programs
update the same counter and checksum on every iteration, starting from
the same RNG state. This is an arithmetic argument only, without Lean.

GCC emitted identical assembly after dropping file directives. All 22
runs returned checksum 7,649,992,882. The timing spread between these
identical builds illustrates noise. The counter labelled `accepted` counts
tautological matches. This loop performs no selection or fitness comparison.

### Genesis counting boundary

Each generation scores 128 − 16 = 112 offspring. Seeds 1–5 scored
4,144 / 17,248 / 8,512 / 13,664 / 15,344 respectively in every trial,
excluding 640 initial genomes. Each seed finished at 512/512 training
bits and 256/256 held-out pairs in [16,31]². Repeated seeds measure
timing variation over the same cases. They add no new test coverage.
The timer includes held-out scoring and some output formatting. The
program does not report unique genomes or accepted improvements.
No exhaustive equivalence, transfer or advantage over random search follows.

### Replay and next test

From the pinned checkout on Linux with Git, Python 3.12.16 and g++ 14.2.0
(Debian, AMD EPYC 9V74 x86-64, single-threaded programs, shared environment,
no CPU pinning), run

```sh
python3 docs/status/replay.py > /tmp/noema-status.jsonl
```

The script builds with `g++ -O3`, also emits assembly with `-O3 -S`,
and shuffles three fresh process launches per block for 11 blocks
(order seed 7, micro seed 42). It sums the five printed Genesis times
per block. Other standard libraries may order tied genomes differently.
A count mismatch stops the replay after printing the offending output.

Next, compare a bounded rewrite evaluator against this control using both
valid and invalid proposals (#3). Record rejected proposals, verified
equivalences and fitness improvements separately. Track independent
Genesis reproduction in #8 and random-search comparisons in #2.

## Historical VM record · original reports

VM ARM64 4 OCPU, ~23 GiB RAM. Experimental files under /tmp/noema-meta-f36ii62k, not production. Existing noema-infer and noema-lab services not modified. Qwen2.5-Coder 3B Q4_K_M, 36 layers, 2048 embedding, 11008 FFN, research license (verify before commercial use).
### Results reported from VM
- Incremental population recount: ~1006–1035x vs full recount on synthetic sparse updates; not AI speedup.
- Q4_K decoder: 524288 sampled weights matched official GGML exactly.
- Gate effective rank estimates layers 0/12/24/35: 783/657/1214/710. Not true rank. Rank-64 approximate factorization retained 15.31% energy; rejected.
- Native language: sense/derive, dependency graph, C++ generation. 10000 updates, 20000 derived evaluations vs 20M dense; 0.1068 vs 5.962142 ms single synthetic trial. No strong incremental baseline yet. Overflow semantics unresolved.
- Genesis: 5 seeds, 58912 mutated candidates, 95.15 ms aggregate; 256/256 held-out per seed on (xy+x+y) mod 256. ~37.1M candidates/min extrapolated, not AGI. Genomes not persisted.
- Micro loop: 20M iterations in 33.07 ms, 36.29B/min extrapolated; compiler may eliminate equivalence check, NOT real evolutionary throughput.
- Lean: Meta, Persistent, Factor and Genesis proofs passed as reported; Language.lean failed on product type syntax, not certified.
- Octahedral connectivity, real hidden-state temporal sparsity, adaptive metacognition, cumulative transfer and full model acceleration remain unproven.
## Next steps
Reproduce raw results, archive source, add independent baselines and CI. Never treat the above as system-wide gains.
