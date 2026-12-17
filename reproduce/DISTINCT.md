# Cycle 6 — distinct seeds under fixed budgets, 2026-12-17

[Plan](https://github.com/danielbenevides-ops/NOEMA/issues/8#issuecomment-7817017119).
Two workers increased validated final elites per second on both hosts.
They found exactly the same 102 successful seeds out of 192 (53.125%).
All 192 final genomes and scores matched across both placements and hosts.
The 102 successes have distinct byte encodings and implement one target
function. They do not establish 102 different algorithms or accepted improvements.

| Host | Workers | Total seconds | Median / worst batch ms | Exhaustive successes/s |
|---|---:|---:|---:|---:|
| EPYC 9V74 | 1 | 4.2212 | 171.18 / 213.09 | 24.16 |
| EPYC 9V74 | 2 | 2.3725 | 93.57 / 117.54 | 42.99 |
| Oracle Neoverse-N1 | 1 | 4.4034 | 183.35 / 235.01 | 23.16 |
| Oracle Neoverse-N1 | 2 | 3.1775 | 125.25 / 198.53 | 32.10 |

Aggregate rate = 102 / sum of 24 batch durations. Aggregate ratios were
1.779× and 1.386×. Median paired ratios were 1.837× and 1.447×.
EPYC won 24/24. ARM won 22/24. In zero-based batches 6 and 19 ARM
went from 178.32 to 198.53 ms and 140.16 to 197.39 ms. All retained.
Host scheduling was uncontrolled. No architecture-only effect follows.

## Protocol

Use the Linux setup in [cycle 3](PINNED.md), Debian GCC 14.2.0-19,
-O3 -march=native, CPUs 0 and 1, taskset. Python 3.10+ and NumPy
(analysis tested on 2.3.5). From the repository root run

```sh
python3 -m reproduce.distinct > replay.jsonl
python3 -m reproduce.check_distinct
python3 -m unittest discover -s reproduce
/opt/noema/lean/bin/lean reproduce/Replay.lean
```

Capture on each host separately. Checks use distinct-arm.jsonl and
distinct-x86.jsonl beside the scripts. Replace both in a disposable copy
to analyze fresh captures. Raw worker columns are seed, initial and final
training scores, held-out matches, exhaustive matches, mutations, hex genome.
Eleven tests passed including corruption checks.

The harness checks the pinned Genesis hash before generating temporary C++.
It changes seed selection, stopping and reporting only. Every seed gets
96 generations, including after training success. Only the final elite
is evaluated. Per placement per host 192 × 96 × 112 = 2064384 mutation
evaluations plus 24576 initial genomes. Repeated candidates are possible.
The early-stop replay protocol from earlier cycles has a different budget.

One excluded warmup on seeds 999 and 1000. Four blocks of six paired
batches, three serial-first in each, order seed 806. Each batch uses the
next eight seeds in 1001–1192. One process runs all eight, or two processes
take alternate offsets on separate CPUs. Primary CPU alternates by batch.
Wall includes launch, search, C++ held-out and exhaustive evaluation and
output collection. Compilation and independent NumPy audit are excluded.

## Verification and limits

All 102 perfect training scores also passed 256 held-out pairs and all
65536 byte pairs. The remaining 90 failed. NumPy independently reproduced
both validation counts for all 768 recorded outputs using uint8 registers.
Reduction modulo 256 commutes with addition, subtraction and multiplication
because 256 divides the unsigned machine modulus. Copy, XOR and AND preserve
the low eight bits independently of high bits. Induction over instructions
therefore preserves the output byte. The independent target uses
(x+1)(y+1)−1 = xy+x+y in the same ring. Training data and evolutionary
search were not independently reconstructed.

Lean 4.12 checked all seven arithmetic theorems. A first unsplit omega
attempt failed. Introducing the quantified variables separately proved
Replay.uniqueSlot (propext, Classical.choice, Quot.sound). Each offset i < 8
maps uniquely to worker i mod 2 and slot floor(i/2). Replay.fixedBudget
uses no axioms. These arithmetic statements do not certify the runtime.
Next evaluate the probability of success across multiple budgets and
fresh seeds before recommending a stopping threshold.
