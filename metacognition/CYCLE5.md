# Cycle 5 · Remaining-budget planning

Keep stale8 as the low-cost control. Finite-horizon planning lost six successes to it overall. The largest loss was on square at the small cap. No production changes.

| Target | Cap | Single | stale8 | One step | Horizon |
|---|---:|---:|---:|---:|---:|
| [Polynomial](plan_poly.csv) | 3712 | 15 | 15 | 15 | 16 |
| Polynomial | 10880 | 27 | 34 | 34 | 33 |
| [Square](plan_square.csv) | 3712 | 17 | 23 | 23 | 17 |
| Square | 10880 | 30 | 43 | 44 | 44 |
| [XOR](plan_xor.csv) | 3712 | 2 | 2 | 2 | 2 |
| XOR | 10880 | 8 | 14 | 14 | 13 |

Each cell counts exhaustive successes in 48 paired requests. Seeds 80000 + 128i, shuffled with RNG 501. Same workers, byte objectives and evaluator as cycle 4. Only the 96 training rows per task from cycle 4 enter the model. Reuse costs zero new training evaluations. Rebuilding each learned policy independently costs 1,330,800 prior evaluations. Per million scored genomes, horizon yields 85.99 reused or 44.89 rebuilt, one step 92.18 or 47.78, stale8 91.31 and single 61.47. Training CPU and inference time are outside this count. No speed claim.

Estimate transition frequencies between score and progress states. Drop censored final nonterminal transitions. Unknown states use the fresh distribution. Set terminal success value to one and failure to zero. For remaining budget b, maximize expected successor value after continuing (b−896) or restarting (b−1024), excluding unaffordable actions. Ties within 1e-12 favor continuing. Every full action decreases b by at least 896, so induction on b yields the best modeled full-batch success probability under exact arithmetic. This does not guarantee real optimality. Partial last batches are executed but valued at zero in planning. On small-cap square the planner made zero restarts versus 51 for stale8. Next model partial batches explicitly.

Local Linux x86-64 only, AMD EPYC 9V74, Python 3.12.16 and g++ 14.2.0. 19 tests passed and non-timing fields matched on replay. Oracle VM untested. [Lean accounting draft](../runtime/Budget.lean) pending compilation and axiom review. The current syscall filter targets x86-64 only.

```bash
set -eu
python3 -m unittest discover
python3 -m metacognition.plan_report
tmp=$(mktemp -d)
for t in poly square xor; do
  python3 -m metacognition.horizon "$t" > "$tmp/$t.csv"
  diff <(cut -d, -f1-6,8- "metacognition/plan_$t.csv") <(cut -d, -f1-6,8- "$tmp/$t.csv")
done
lean runtime/Budget.lean
```

## Oracle ARM64 follow-up

Supersedes the earlier pending checks. Linux aarch64, Python 3.14.4, g++ 15.2.0 -O3, nice 10. Little-endian ARM64 now selects AUDIT_ARCH_AARCH64 with unchanged syscall list. A getpid probe after confine terminated with SIGSYS. All 19 local x86 tests passed again.

[Raw data](arm.csv) use polynomial Genesis, 16 paired seeds 100000+128i per cap. Shuffle six jobs per seed with RNG 910+i. Exhaustive oracle required. Second run matched all recorded fields except ns. Shared process startup excluded. Worst request 29.165 ms. Small sample, no superiority claim.

| Cap | Single | stale8 | Horizon |
|---|---:|---:|---:|
| 3712 | 5 | 6 | 5 |
| 10880 | 9 | 11 | 11 |

```sh
python3 -m metacognition.arm fit | nice -n 10 python3 -m metacognition.arm
/opt/noema/lean/bin/lean runtime/Budget.lean
```

Lean 4.12.0 exited 0 without sorry. Over natural numbers fits bounds full batches including reset, partialFits bounds truncated batches and decreases proves strict budget descent. All three report propext and Quot.sound. Only fits also reports Classical.choice. Implementation correspondence and policy optimality remain outside the proof.
