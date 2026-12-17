# Cycle 3 · Verified solutions per second on Genesis

Restarting a population after one eight-generation batch without a strict training score increase achieved **48.135 exact successes/s**. Persistent single search achieved **28.392/s**. Both used one search process and a separate verifier. This comparison concerns repeated attempts at the same byte arithmetic target.

## Design and decision

The hypothesis was that keeping processes alive and reacting to stagnation in batches could offset scheduling costs. The [pilot](pilot.csv) used 32 groups starting at 4000. The leading rule, stale8, reached 52.71/s versus 27.03/s for single. We [froze the rule on issue 5](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7816092770) before timing new groups.

The held-out runs used 96 base seeds 20000 + 128i for i from 0 through 95, split into 12 blocks of eight. New populations use successive seeds within that group, capped at 128 starts. Three repeats reused the same groups. Block and policy order were shuffled with Python Random(20000 + repeat). All policies ran serially. The clock starts per request before population initialization. A result must reach the controller with score 512 within 32 ms. A generation in progress can finish late and is still charged. The separate verifier then checks every byte pair before credit. At most one success per request.

Rate = total credited requests divided by total block seconds, including process launch, resets, IPC, search, exhaustive verification and cleanup. Compilation, CSV writing and the redundant offline Python audit are excluded. The cutoff governs search acceptance only. Scheduler preemption, cleanup and validation can extend elapsed time. A missing reply beyond the 100 ms grace period aborts the run. No timeouts were discarded.

| Policy | Exact / 288 | Total s | Exact/s | Median / max request ms | Mutations scored |
|---|---:|---:|---:|---:|---:|
| Cold single, batch 128 | 165 | 7.446 | 22.161 | 26.06 / 78.01 | 2,690,464 |
| Persistent single, batch 1 | 157 | 6.383 | 24.595 | 27.52 / 35.10 | 2,379,888 |
| Persistent single, batch 128 | 174 | 6.128 | 28.392 | 23.65 / 38.46 | 2,759,456 |
| Four populations, cumulative UCB | 224 | 6.090 | 36.784 | 18.31 / 59.74 | 2,271,136 |
| Fixed restart every 8 | 122 | 7.331 | 16.641 | 32.08 / 35.82 | 2,833,824 |
| Fixed restart every 32 | 214 | 5.955 | 35.935 | 21.05 / 39.46 | 2,490,320 |
| Restart on stagnation, stale8 | 241 | 5.007 | 48.135 | 14.94 / 34.88 | 1,907,472 |

Request latency excludes shared lifecycle overhead. Each start adds 128 initial evaluations outside the mutations column. Stale8 made 1,432 starts and returned 82 distinct exact genomes. Repeated successes count toward service throughput. They do not represent new tasks or accepted code changes.

- Persistent workers reset population and RNG on every new seed. Cold recreates both processes for each request. Other policies reuse processes for eight requests. A batch stops early on training success, deadline or the original 2,000-generation cap.
- UCB uses cycle 2 optimism on binary batch gains across four workers, advancing one worker at a time. All restart controls and UCB use batches of eight. Stale8 continues after any strict gain and resets after a flat batch. It only sees training scores. Fixed restart every eight was worst, showing the cost of dropping improving searches.
- Rates for stale8 vs persistent single were 49.54 vs 29.68, 50.43 vs 29.39 and 44.68 vs 26.20 across repeats. Pooled ratio **1.695×**. A paired percentile bootstrap (10,000 samples of 12 blocks with replacement, RNG 731, repeats kept together) gave 95% interval 1.189–2.357. Stale8 won 10/12 blocks. Worst gap was −31.57 successes/s. Against UCB the ratio was 1.309× (1.132–1.470). Intervals describe block variability on one host and one workload.
- Search uses the existing pinned Genesis loop. For a fixed seed, a batch applies the same deterministic generation transition repeatedly. Inductively equal population and RNG state imply identical next mutations and sorted population. IPC only observes state. With a nonbinding deadline and matched stopping, splitting a batch preserves state. Restarting changes the search trajectory by design.
- The [oracle](../runtime/oracle.cpp) computes low bytes independently using the [cycle 2 projection argument](CYCLE2.md) and (x+1)(y+1)−1 = xy+x+y. The [Python cross-check](recheck.py) agreed on 1,297 timed verifications spanning 182 distinct genomes. All passed all 65,536 pairs. No candidate alters the evaluator. Both processes retain the Linux seccomp allowlist and per-process 2 CPU seconds and 128 MiB limits.

## Reproduction

Linux x86-64, AMD EPYC 9V74, g++ 14.2.0 with libstdc++ and -std=c++17 -O3, CPython 3.12.16. From repository root:

```sh
set -eu
python3 -m unittest discover -v
python3 -m metacognition.rates metacognition/pilot.csv metacognition/timing*.csv
python3 -m metacognition.paired metacognition/timing*.csv
python3 -m metacognition.recheck metacognition/timing*.csv
tmp=$(mktemp -d)
for r in pilot 0 1 2; do
    python3 -m metacognition.throughput "$r" > "$tmp/$r.csv"
done
python3 -m metacognition.paired "$tmp"/[012].csv
python3 -m metacognition.recheck "$tmp"/[012].csv
```

15 tests passed locally. Fresh timing runs vary with contention. [Repeat 0](timing0.csv), [repeat 1](timing1.csv), [repeat 2](timing2.csv) record seed, population starts, mutated evaluations, IPC batches, best score and genome, on-time training success, exhaustive credit and elapsed nanoseconds. Overhead is charged once to the first row of each process block. A late training success gets zero credit.

Keep this rule experimental. Next test its transfer across different target functions and deadline ranges, with the same strong single control. Portable isolation, CI and hard end-to-end latency guarantees remain open.
