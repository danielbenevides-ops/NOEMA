# Front 5 · Does forgetting improve scheduling?

**Decision.** Keep cumulative UCB and a single search as controls. The 64-action window underperformed cumulative UCB in both simulations and solved one fewer live group. No deployment or change to Genesis.

## Reproduce locally

Base Genesis source from 65be2e9, pinned by SHA-256 in the driver. Linux x86-64 with seccomp, AMD EPYC 9V74, CPython 3.12.16, g++ 14.2.0, libstdc++, C++17 -O3. From the repository root, in a disposable checkout:

```sh
set -eu
tmp=$(mktemp -d)
python3 -m unittest discover -v
python3 -m metacognition.costs > "$tmp/costs.csv"
cmp metacognition/costs.csv "$tmp/costs.csv"
python3 -m metacognition.live > "$tmp/live.csv"
cut -d, -f1-10 "$tmp/live.csv" > "$tmp/replayed"
cut -d, -f1-10 metacognition/live.csv > "$tmp/archived"
cmp "$tmp/archived" "$tmp/replayed"
python3 -m metacognition.audit > "$tmp/audit.csv"
cmp metacognition/audit.csv "$tmp/audit.csv"
python3 -m metacognition.summary
```

11 local tests passed. The second live run reproduced every field except timing, excluded from comparison. The [trial archive](live.csv) keeps first-run timing. The audit reads the committed live archive. Different standard libraries can reorder tied scores. If the source changes, review the instrumentation before changing the digest.

## Variable costs · simulation

Hypothesis: discarding stale observations improves adaptation to an unknown reversal. For seeds 2000–2063, a trial has 512 resource units. Actions cost (1,2,3,4). Hit percentages start at (10,30,60,95). In change trials they become (30,40,30,20) at a uniform integer threshold from 128 through 384. The draw uses spent units **before** the action. Policies share the potential outcome table indexed by spent units and arm.

Fixed uses the best expected stationary reward per cost (arm 3 when stable, arm 0 under a reversal averaged over its timing). Uniform cycles through affordable arms. For cumulative UCB and window, take the full history or last 64 decisions respectively. Sample unobserved affordable arms first, then maximize

$$ (s_i/n_i + \sqrt{2\ln(t)/n_i}) / c_i $$

where t counts retained decisions, s hits, n pulls, c cost. This is a heuristic. The driver checks each positive integer cost against remaining units before execution. By induction, spent starts at zero, increases by at least one per step and never exceeds the cap. Cost 1 ensures full use here.

| [Raw trials](costs.csv) | Fixed | Uniform | Cumulative | Window | Window vs cumulative W/T/L | Worst paired gap |
|---|---:|---:|---:|---:|---:|---:|
| Stable mean hits | 121.25 | 100.16 | 88.59 | 82.94 | 10/2/52 | −25 |
| Random change mean hits | 102.41 | 81.16 | 110.89 | 99.45 | 6/4/54 | −35 |

The window beat uniform on 60 change seeds, yet lost to cumulative on 54. Equal budgets make mean hits divided by 512 the reward per unit.

## Live Genesis · one real task

Each of 64 groups uses seeds b through b+3 for b = 3000, 3004, …, 3252. Each policy starts fresh, in shuffled order seeded by b. The driver inserts a blocking input before each generation in a temporary copy of [Genesis](../genesis/genesis.cpp). The original mutation loop, training score and sorting are unchanged. No prerecorded reward is used.

Each initialized search costs 128 scored genomes. A decision advances one population by 112 mutated evaluations. The cap is 11,264 scored genomes including initialization, allowing 96 decisions for four workers or 99 for a single worker (48 units left). Stop at training score 512 or exhaustion. Reward is one for a strict increase in the selected population's best training score. This counts improved generations, never accepted mutations. Each search has its own 64 training samples. Comparing their scores can favor an easier sample.

Single runs only seed b. Fixed commits to the best initial training score. Greedy reselects the current leader. With elitism and first-index tie breaking, the chosen leader never loses score and all others stay fixed, so greedy repeats fixed. Both produced identical actions. Uniform rotates. Both UCB policies see only past action/reward pairs. The window and cumulative policies differed in action sequences in 25 groups. After stopping, the best training genome is checked on [16,31] squared without feeding results back.

| Policy | Perfect /64 | Mean correct /256 | Minimum | Mutations scored, total | Improved generations | Median / max ms |
|---|---:|---:|---:|---:|---:|---:|
| Single | 42 | 173.88 | 0 | 438928 | 252 | 21.54 / 37.17 |
| Fixed | 34 | 139.63 | 0 | 461216 | 166 | 33.80 / 68.81 |
| Greedy | 34 | 139.63 | 0 | 461216 | 166 | 34.76 / 51.27 |
| Uniform | 41 | 167.03 | 0 | 460320 | 296 | 32.52 / 47.38 |
| Cumulative | 45 | 182.38 | 0 | 409808 | 307 | 27.55 / 66.43 |
| Window | 44 | 179.36 | 0 | 411488 | 304 | 30.12 / 56.19 |

Elapsed time includes startup, IPC, scheduling, evolution and cleanup, excluding compilation and offline scoring. Workers advance serially. Single was faster by median. The live budget counts evaluations, not measured time. UCB alone solved 14 groups in the pairwise comparison with single, single alone solved 11. The two-sided exact sign test gives 2 times the sum of binomial coefficients (25 choose k) for k=0…11 divided by 2^25, approximately 0.690. No clear advantage. Replays do not increase the sample size.

### Independent check and boundaries

The Python evaluator reduces each register to its low byte after every instruction. Projection modulo 256 commutes with unsigned 32-bit addition, subtraction and multiplication because 256 divides 2^32. AND and XOR act bitwise and copying preserves low bits. Registers agree initially modulo 256, so induction over all eight instructions proves agreement of the output byte. This is a mathematical argument without Lean certification.

[Offline audit](audit.csv) checked every distinct held-out winner on all 65,536 input pairs. All 91 passed. These genomes solve the same target, not 91 new capabilities. No candidate was promoted. Raw action digits are worker indices. Counts exclude offline validation.

Bubblewrap failed to initialize networking in this environment. The dedicated worker instead installs a fail-closed Linux syscall allowlist before population initialization, with 2 CPU seconds, 128 MiB address space per process, no core dumps and a 3-second read wait. A disallowed getpid probe terminated with SIGSYS. Only the reviewed fixed-size Genesis bytecode interpreter runs genomes. The filter is specific to this build, not a general sandbox. Compilation and the trusted Python controller run outside it. No whole-trial deadline, ARM validation or CI yet.

**Next hypothesis.** Startup and per-generation IPC may offset evaluation savings. Compare persistent batched workers with single search on fresh seeds under a wall-clock cap, tracking exact solutions per second and tail latency. Keep held-out scoring external.
