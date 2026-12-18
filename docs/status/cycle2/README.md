# Independent replay · issue #7 · 2026-12-17

Hypothesis: the published conclusions survive independent execution with
fixed inputs. Integration test: does changing only the roadmap leave
the reservoir evaluation unchanged? It does not.

Linux x86-64 guest, AMD EPYC 9V74, GCC 14.2.0, Python 3.12.16, NumPy 2.3.5,
SciPy 1.17.0. Shared CPU, no pinning. GitHub blob hashes checked on download.
Use disposable copies of the indicated commits. The commands below run
from each copy's root. Use the same output directory throughout.
Review source before execution. No generated candidate binaries are needed.

```sh
export OPENBLAS_NUM_THREADS=1
out=$(mktemp -d)
# #9 at 7ed36531170df0e01be22b5bfdd13078c7e7e897
python3 -m unittest discover -s agents
# #10 at 164d133041361c8f1d1bda35bf7e681b07077f07
python3 -m unittest discover -s metacognition
python3 -m metacognition.benchmark > "$out/rerun.csv"
cmp "$out/rerun.csv" metacognition/results.csv
cp ROADMAP.md "$out/roadmap10"
# #12 at efc27f145868116d1d1613e4b92d96435fbb079c
python3 -m unittest discover -s reproduce
python3 reproduce/genesis.py > "$out/rerun-genesis.jsonl"
# #13 at 6f20e2eedff3969eb2a7c48b7717483e9b1048ec
python3 -m unittest discover -s ascension
python3 ascension/differential.py > "$out/rerun-ascension.jsonl"
python3 ascension/summary.py < "$out/rerun-ascension.jsonl"
mkdir "$out/changed"
cp README.md "$out/changed/"
cp "$out/roadmap10" "$out/changed/ROADMAP.md"
module="$PWD/ascension"
(cd "$out/changed" && PYTHONPATH="$module" python3 - <<'PY'
from differential import measure, reservoir
for seed in (42, 137, 911):
    measure('reservoir', seed, *reservoir(seed))
PY
) > "$out/changed.jsonl"
# #13 topology code at 03cca031e3acaa53da2ae038b4a9785b5393ad05
python3 -m unittest discover -s ascension
python3 ascension/topology.py > "$out/topology.jsonl"
python3 ascension/topology.py --summary < "$out/topology.jsonl"
# Compare at 6bff9b3cef70f5ffe975d0bf809c4d4a4fb43d54
cmp "$out/topology.jsonl" ascension/topology.jsonl
```

## Results and boundaries

- Tests passed by suite: coordination 24, allocation 11 (including the initial 5), reproduction 2,
  Ascension 8 including the earlier 4. These are local tests of pinned
  snapshots. No combined release or CI pass is implied.
- Scheduling matched [all 768 rows](https://github.com/danielbenevides-ops/NOEMA/blob/164d133041361c8f1d1bda35bf7e681b07077f07/metacognition/results.csv).
  On seeds 1000–1063, worst UCB1 minus fixed was +75 after reversal,
  −55 when stable and −38 when flat. Four policies share 512 pulls per run
  and identical reward tables per seed. Training used seeds 0–15.
- [Genesis](rerun-genesis.jsonl) replicated all seed scores and counts
  in both x86 builds over seven shuffled pairs (order seed 8).
  Median / worst totals in ms: 112.592 / 122.590 for -O3 and
  105.871 / 121.996 with -march=native. Checked against both archives
  at dc3b47ddbfe1f02d22fa9bb860dd547568f68026 using reproduce.compare.read
  with x86_64. Reusing seeds 1–5 adds no test coverage.
- [Projection replay](rerun-ascension.jsonl) matched every non-timing field
  of the archived 15 cases. Five shuffled rounds × four methods per case.
  At k=8 the best dense median divided by hybrid was 20.37–22.70.
  Hybrid lost to incremental in 2/3 seeds. Worst hybrid across all cases
  was 109.692 ms at k=2048. Dense won all reservoir comparisons.
- [Changed corpus](changed.jsonl) uses the same weights and training README
  (blob 8750efa3b5573ee06a9b2bde5e14b5e760abb8dd). The held-out blob
  changed from 0edc07c5eb3538d3d50f2c860c418cde22ce2a13 to
  6084fcd60a05e39d84cca31724f6c3fe70bada19. For B bytes, input t predicts
  byte t+1 for t=0 through B−2, giving B−1 predictions. All methods
  agreed on top-1 within each run. Correct counts by seed 42/137/911
  changed from 260/272/262 of 937 to 406/414/409 of 1,527.
  All 128 coordinates changed on every transition in both corpora.
  Never compare these counts as model gains. Pin input hashes before merging.
- [Topology](https://github.com/danielbenevides-ops/NOEMA/blob/6bff9b3cef70f5ffe975d0bf809c4d4a4fb43d54/ascension/topology.jsonl)
  matched byte for byte on seeds 100–119. Octahedral minus cycle on bytes
  ranged from −2.882 to +1.921 percentage points, with six wins in 20.
  On lag 7 it beat shuffled wiring by 0.140 points on average, with ten
  wins, one tie and nine losses. Lag 3 saturated. These are small dense
  simulations. No sparse kernel speed or real Qwen quality was measured.

## Second runtime snapshot and coordination

At #9 above, the hybrid and exact schedulers achieved identical total
priority in each of 1,000 generated assignments (seed 43). Totals were
33,779 each versus 33,406 greedy. This checks the hybrid against its own
fallback on synthetic inputs. It cannot establish a universal runtime gain.

At #10 a44df4438d99b4f34bbab83a7a9293c4d2715b33, set CHECK to the absolute
path of [check_genomes.py](check_genomes.py) from this PR. Use Linux x86-64
with the supplied worker limits. No changes to the trusted evaluator.

```sh
python3 -m unittest discover -s metacognition
python3 -m metacognition.live > "$out/local.csv"
cut -d, -f1-10 "$out/local.csv" > "$out/actual"
cut -d, -f1-10 metacognition/live.csv > "$out/expected"
cmp "$out/actual" "$out/expected"
python3 -m metacognition.summary
python3 "$CHECK" metacognition
```

The cost replay test matched costs.csv byte for byte. With variable costs
and random changes, cumulative UCB averaged 110.89 hits versus 99.45
for the window on seeds 2000–2063. The window lost 54/64 paired trials
to cumulative UCB, worst deficit 35.

All 384 rows matched [the archive](https://github.com/danielbenevides-ops/NOEMA/blob/a44df4438d99b4f34bbab83a7a9293c4d2715b33/metacognition/live.csv)
except wall time (see [local timings](live-times.csv), keyed by seed and policy).
Base seeds 3000:3256:4, evaluation cap 11,264 including initial populations.
Early stopping means actual costs differ. Single search took 16.49 ms
median (33.51 worst), cumulative UCB 23.06 (39.87 worst). Times include
worker startup and exclude held-out evaluation. No performance recommendation.

The independent checker uses NumPy uint8 over the Cartesian product of
all bytes. Reduction modulo 256 commutes with addition, subtraction and
multiplication because 256 divides 2³². XOR, AND and copy depend only
on the corresponding low bits. By induction over eight instructions the
low byte in every register matches unsigned 32-bit Genesis execution.
The held-out slice matched for all 193 distinct finalists. All 91 with
perfect held-out scores matched the target on 65,536 pairs each. This
finite check covers these genomes only. No Lean certificate was generated.
