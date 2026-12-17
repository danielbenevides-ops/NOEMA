# Cycle 6 · Partial final batches

Hypothesis: treating the last one to seven generations as worthless distorts restart decisions. Reuse the 96 uninterrupted polynomial training runs from cycle 4. For an exact success after B batches costing C evaluations, the last batch used (C−128−896(B−1))/112 generations. Divide hits within k generations by all observed outgoing transitions from the state. Use this empirical probability when the remaining budget fits k full generations but no full batch. Unknown states use the fresh distribution. Preserve the cycle 5 planner as control.

| Cap | Single | stale8 | Previous | Partial |
|---|---:|---:|---:|---:|
| 2576 | 6 | 7 | 6 | 7 |
| 3712 | 9 | 14 | 9 | 14 |
| 10880 | 20 | 19 | 18 | 19 |

[Raw results](tails.csv) count exhaustive successes in 32 paired requests per cell on xy+x+y modulo 256. Repeats matched except timing. Base seeds 120000+128i, shuffled per group with 620+i. Total scored genomes for partial were 383520 versus 383616 for stale8, excluding historical training. At the largest cap partial lost one success to single and its worst request took 30.67 ms versus 17.72 ms for stale8. Timings exclude shared startup. No throughput win established. Some states have one training observation. Next test smoothed estimates across targets on new seeds before considering promotion.

Oracle Linux ARM64, Python 3.14.4, g++ 15.2.0 -O3. Training counts prepared locally from the archive. From a disposable checkout:

```sh
python3 -m metacognition.tails fit | nice -n 10 python3 -m metacognition.tails
/opt/noema/lean/bin/lean runtime/Budget.lean
python3 -m unittest discover
```

22 tests passed on local x86-64. Lean 4.12 on ARM64 checked tailIndex with propext, Classical.choice and Quot.sound. For 112 ≤ b < 896 the index floor(b/112) is between 1 and 7 and maximal under the budget. This theorem does not establish probability calibration.
