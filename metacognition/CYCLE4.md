# Cycle 4 · Learning when to restart Genesis

**Decision:** retain both controls. Learning beat single search in four cells but failed to improve on the fixed stagnation rule. Single search won both square cells. Each entry counts exhaustive successes in 48 paired attempts.

| Target modulo 256 | Evaluation cap | Single | Flat batch restart | Learned |
|---|---:|---:|---:|---:|
| [xy+x+y](learn_poly.csv) | 3712 | 12 | 14 | 14 |
| xy+x+y | 10880 | 28 | 41 | 41 |
| [Square of x+y](learn_square.csv) | 3712 | 17 | 15 | 15 |
| Square of x+y | 10880 | 39 | 36 | 35 |
| [Product XOR sum](learn_xor.csv) | 3712 | 5 | 8 | 8 |
| Product XOR sum | 10880 | 12 | 17 | 17 |

## Protocol

Each target trains separately on 96 uninterrupted runs (seeds 50000–50095, cap 5504). A state records whether the last eight generations raised the best score, plus its integer quotient by 64. A new population has its own state. For each state count visits n and exact next-batch hits h. Estimate fresh probability f = (h_new+1)/(n_new+2). Estimate continuation probability p = (h+8f)/(n+8). Restart when f/1024 exceeds p/896. A full batch costs 8 × 112 evaluations, and initialization adds 128. Unknown states and budgets below 1024 default to continuing. This is a one-step estimate with hand-selected smoothing. No test outcomes feed back into the rule.

Freeze decisions before testing. For each target, shuffle the three policies and two caps over 48 seeds 60000+128i with RNG 439. Restarts use successive seeds. Each initialization and every mutated evaluation count against the cap. Partial final batches are allowed. Only training-perfect candidates go to the separate exhaustive verifier. Square uses the identity (x+y)² = x²+2xy+y². XOR commutes, and the original polynomial identity and byte semantics follow [cycle 3](CYCLE3.md). All checks cover 65,536 byte pairs for a success. No production changes.

For square, the learner continued after flat scores 384–447 but restarted at 320–383. At the larger cap it made 176 restarts vs 177 for the fixed rule and solved one fewer request. The other objectives mostly reproduced the fixed rule. Worst deficit against single was four solves. The learned policy spent 1,494,192 evaluations for 130 successes vs 1,487,376 for 131 fixed and 1,535,648 for 113 single. Fitting required another 1,330,800 evaluations. These are repeated attempts at three targets, not independent new skills. No speedup claim.

## Reproduction

Same Linux x86-64 environment and restrictions as cycle 3. CPython 3.12.16, AMD EPYC 9V74, g++ 14.2.0 -O3. Workers persist for 12 trials. The 500 ms search guard aborts on overrun. CSV ns includes resets, search and verification, excluding shared startup. Trace entries record pre-batch state and resulting score. Spent minus 128 times starts gives mutated evaluations.

```bash
set -eu
python3 -m unittest discover
python3 -m metacognition.learn_report
tmp=$(mktemp -d)
for t in poly square xor; do
  python3 -m metacognition.learn "$t" > "$tmp/$t.csv"
  diff <(cut -d, -f1-6,8- "metacognition/learn_$t.csv") <(cut -d, -f1-6,8- "$tmp/$t.csv")
done
```

17 tests passed. All three replays matched except excluded timings. Next test longer-horizon decisions conditioned on remaining budget and compare against always continuing on new targets.
