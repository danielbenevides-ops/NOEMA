# S8 formal optimization progress

The median of seed medians was 2.95183× for Shift4 and 3.23095× for pair packing against a seven-row byte transition table on Oracle ARM64. Each seed used 2,000 sequences of length 64–256, 21 rounds alternating timing order and one traversal per timed batch. Input generation, correctness checks and constexpr compilation are outside timing. Data are reused across rounds. This measures warm throughput. Some pair minima fell below 1×. Separate runs on a shared VM cannot establish a stable improvement in latency.

Each executable checked all 7,686,400 combinations of lengths 0–7 and eight starting states against the branch reference, including all tail lengths, then checked the random corpus. A multiplication candidate using 0x8421 failed correctness and was discarded.

The previous checklist remains at 4/7. Both 5× and 10× against the optimized reference remain open. Lean proves direct vs packed evaluation for arbitrary lists of valid adjacent swaps and separately verifies the little-endian bit layout. End-to-end certification remains open, including linking the bit-vector and natural-number models and verifying C++ memory access, table construction and execution.

## Reproduction

Run from this directory on little-endian ARM64 with Lean on PATH.

```sh
set -e
lean Shift4.lean
lean PairShift4.lean
for name in CheckShift4 PairShift4
do
  g++ -O3 -std=c++17 -fconstexpr-ops-limit=100000000 "$name.cpp" -o "$name"
  ./"$name"
done
```

## Recorded outputs

Columns give seed, median speedup and minimum speedup.

```text
Lean (version 4.12.0, aarch64-unknown-linux-gnu, commit dc2533473114, Release)
'Shift4.correct' depends on axioms: [propext, Quot.sound]
'PairShift4.packed' depends on axioms: [propext, Classical.choice, Lean.ofReduceBool, Quot.sound]

CheckShift4
g++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0
checks 7686400
41001 2.97971 2.64466
41011 2.95183 2.75034
41017 2.94022 2.82526
41023 2.9497 2.6712
41039 2.96582 2.79465

PairShift4
checks 7686400
41001 3.23095 0.129741
41011 3.20597 0.462682
41017 3.22772 0.128823
41023 3.25533 2.10065
41039 3.24264 0.129014
```

## Earlier measurements

Archived console summaries for the same seeds in order, with 30 traversals per timed batch. Different references and workloads prevent direct comparison with this cycle.

| Experiment | Reference | 41001 | 41011 | 41017 | 41023 | 41039 |
|---|---|---:|---:|---:|---:|---:|
| Shift4Byte | branches | 4.26654 | 4.21856 | 4.24616 | 4.21545 | 4.24285 |
| Heterogeneous | switch | 14.0685 | 13.9637 | 13.9072 | 13.9558 | 13.9013 |
| Heterogeneous | table | 2.78645 | 2.74775 | 2.74243 | 2.7514 | 2.75461 |
| Reset | table | 3.47354 | 3.40698 | 3.5293 | 3.49127 | 3.29947 |
| ResetNEON | table | 3.56798 | 3.49993 | 3.60012 | 3.58681 | 3.37996 |
