# Cycle 8 · Learning from paired first decisions

**Result.** No demonstrated transfer gain. The primary learner chose exactly the stale8 action in every test case. An exploratory threshold recovered one failure and tied the simple reset-first control. Keep the controls.

After the initial eight generations we fork logically by replaying the same seed twice, once keeping and once resetting the population. All later choices use stale8. The driver checks that both first states match. A score of 512 must pass the existing exhaustive oracle. Early successes with no decision stay in the denominator. This design isolates the first intervention only.

Train on [poly](regret_poly.csv), [square](regret_square.csv) and [xor](regret_xor.csv), 24 groups each starting at 200000 with stride 128, caps 3712 and 10880. Of 144 pairs only 11 disagreed on exact success. For each cap and progress/score state tally reset successes minus keep successes. Override stale8 when absolute margin reaches two. The 288 training runs cost 1,531,680 scored genomes. [Frozen margins](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7816831989) and [exploratory rule](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7816835736) were recorded before testing.

## New functions and new seeds

| Objective modulo 256 | Cap | Keep first | Reset first | stale8 | Learned | Exploratory |
|---|---:|---:|---:|---:|---:|---:|
| [Squared difference](regret_difference.csv) | 3712 | 5 | 8 | 7 | 7 | 7 |
| Squared difference | 10880 | 16 | 17 | 16 | 16 | 16 |
| [xy−x](regret_product.csv) | 3712 | 13 | 12 | 14 | 14 | 14 |
| xy−x | 10880 | 20 | 22 | 21 | 21 | 22 |
| [(x XOR y)+x](regret_mixed.csv) | 3712 | 5 | 6 | 6 | 6 | 6 |
| (x XOR y)+x | 10880 | 14 | 15 | 15 | 15 | 15 |
| Total | | 73 | 80 | 79 | 79 | 80 |

Test seeds 220000+128i, i=0…23, shuffled order RNG 811+i. Each pair gets a third live execution of the frozen learner. All 144 matched the selected branch in initial state, exact outcome and cost. Paired controls used 1,257,840 evaluations. Learned used 610,304 plus training. The exploratory rule uses paired outcomes only. With threshold one it changes four product decisions at cap 10880 (gain5), recovers seed 221792 and costs 612,976 evaluations. One difference on related byte functions is weak evidence. No speed or broad generalization claim. Next estimate errors over more independent training pairs and assess a later intervention separately.

## Reproduce

Oracle Linux ARM64, g++ 15.2.0 -O3, Python 3.14.4, disposable directory, nice 10. CSV costs include starts and mutations. Chosen 1 means reset when a decision exists. Independent verifier uses (x−y)²=x²+y²−2xy, xy−x=x(y−1) and XOR commutativity. Three new tests passed on Oracle and 27 locally. Lean 4.12 checked regretBalance using propext and Quot.sound. Common successes cancel in the margin. This proves the tally identity only.

```bash
set -eu
tmp=$(mktemp -d)
for t in poly square xor; do
  nice -n 10 python3 -m metacognition.regret "$t" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/regret_$t.csv"
done
python3 -m metacognition.regret fit > "$tmp/model"
for t in difference product mixed; do
  nice -n 10 python3 -m metacognition.regret "$t" < "$tmp/model" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/regret_$t.csv"
done
python3 -m metacognition.regret_report
python3 -m unittest metacognition.test_regret
/opt/noema/lean/bin/lean runtime/Budget.lean
```

Report columns are task, cap, keep, reset, fixed, learned, changes, wins, losses, fixed cost and training-pair or learned cost. Training scores are in-sample.
