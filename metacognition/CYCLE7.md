# Cycle 7 · Transfer with an uncertainty fallback

**Decision:** keep the fixed control. Guarded transfer reproduced its exact success flags in every paired trial. Unguarded pooling solved one additional XOR request (seed 150256, cap 10880). No evidence of improved accuracy from abstention here.

| Target | Cap | Single | Fixed stale8 | Target trained | Pooled | Guarded |
|---|---:|---:|---:|---:|---:|---:|
| [Polynomial](transfer_poly.csv) | 3712 | 5 | 8 | 8 | 8 | 8 |
| Polynomial | 10880 | 10 | 16 | 16 | 16 | 16 |
| [Square](transfer_square.csv) | 3712 | 7 | 7 | 7 | 7 | 7 |
| Square | 10880 | 17 | 21 | 21 | 21 | 21 |
| [XOR](transfer_xor.csv) | 3712 | 4 | 3 | 4 | 3 | 3 |
| XOR | 10880 | 10 | 8 | 9 | 9 | 8 |
| Total | | 53 | 63 | 65 | 64 | 63 |

Each cell counts exhaustive successes out of 24. For each objective the transfer model uses only the other two objectives' cycle 4 training rows, 96 each. The local control separately fits the target. No new training evaluations. Generating the three historical sets cost 1,330,800 evaluations. All three objectives were previously studied, so this tests withholding data from fitting only.

Use cycle 6 partial planning. Resample paired trajectory indices with replacement 32 times (RNG 710), preserving within-run dependence and shared seeds across tasks. At each eligible decision use the pooled action only with at least eight observed outgoing transitions per source, both individual planners agreeing with the pool and at least 26 bootstrap votes for the pooled action. Otherwise restart on a flat batch. These thresholds were fixed before testing.

Of 593 eligible decisions 524 passed. First failing condition was sparse data 28 times, source disagreement 33 times and unstable votes 8 times. Fallback changed 31 proposed actions. Agreement measures sensitivity to the sample, not a calibrated probability of being right. In particular the XOR losses against single search warrant testing a fallback that estimates the value of continuing instead of always using stale8. No deployment.

## Reproduce

Oracle Linux ARM64, Python 3.14.4, g++ 15.2.0 -O3, nice 10. Seeds 150000+128i, shuffled jobs with RNG 710+i. Per-request ns includes search and on-demand planner calls, excluding shared setup and model fitting. Pooled and guarded policies share cached values. Worst observed request 189.17 ms. No timing comparison intended.

```bash
set -eu
tmp=$(mktemp -d)
python3 -m metacognition.transfer fit > "$tmp/train.json"
for t in poly square xor; do
  nice -n 10 python3 -m metacognition.transfer "$t" < "$tmp/train.json" > "$tmp/$t.csv"
  diff <(cut -d, -f1-6,8- "metacognition/transfer_$t.csv") <(cut -d, -f1-6,8- "$tmp/$t.csv")
done
python3 -m metacognition.transfer_report
python3 -m unittest discover
/opt/noema/lean/bin/lean runtime/Budget.lean
```

24 local x86 tests passed. Lean 4.12 on ARM64 checked bootstrapThreshold with propext, Classical.choice and Quot.sound. It proves the integer threshold for 80% of 32 votes only.

All 720 Oracle requests were repeated. Every recorded field except timing matched.
