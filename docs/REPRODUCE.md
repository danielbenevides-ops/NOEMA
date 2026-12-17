# Reproduction

From repository root, use Python 3, g++ and Lean 4.12. Run in a disposable checkout.

```sh
python3 language/noema_lang.py
python3 language/compiler.py
g++ -O3 genesis/genesis.cpp -o /tmp/noema-genesis
/tmp/noema-genesis
g++ -O3 evolution/micro.cpp -o /tmp/noema-micro
/tmp/noema-micro
lean formal/Genesis.lean
lean formal/Factor.lean
lean formal/Meta.lean
lean formal/Persistent.lean
```
Language.lean is a known failed proof draft. Ascension scripts contain VM-specific model/library paths and need porting; gguf.py generates tensor metadata. No weights included. Generated demos, binaries and CIR outputs are not archived; language scripts regenerate them. Benchmark results in STATUS are historical reports, not CI results. Original production VM service sources have not been archived. Do not execute unreviewed evolved code outside a bounded interpreter.

## Genesis replay — issue #8, 2026-12-17

Hypothesis: the archived Genesis source reproduces the VM aggregate count
and held-out scores under both GCC builds. From the repository root run

```sh
python3 -m unittest reproduce.test_genesis
python3 reproduce/genesis.py > replay.jsonl
tail -1 replay.jsonl
```

The tests check the committed [raw archive](../reproduce/genesis.jsonl)
and malformed inputs. The second command builds in a temporary directory
and checks live results. Use its exit status. A different library may
resolve equal-score sort ties differently. Preserve divergent output.
Only run reviewed source in a disposable environment. Timeouts alone
provide no sandbox.

Source 65be2e9a75d094f5808c95c2c6ded15688a7cab2, AMD EPYC 9V74
x86-64, GCC 14.2, Python 3.12.16. Seven pairs in randomized order
(Python seed 8), no warmup. Each time sums five internal timers,
including held-out scoring but excluding initialization and compilation.

| GCC flags | Median ms | Worst ms |
| --- | ---: | ---: |
| -O3 | 112.235 | 165.762 |
| -O3 -march=native | 103.666 | 150.658 |

Native was faster in 7/7 pairs on this host. Neither median reproduced
the historical ARM VM time of 95.15 ms. Hardware and load differ.
This compares compiler flags only. No algorithmic speedup follows.

Every run matched. Seeds 1–5 yielded 4144 + 17248 + 8512 + 13664 +
15344 = 58912 mutation evaluations, excluding 5 × 128 initial genomes.
Each generation replaces 128 − 16 = 112 entries, hence 526 generations
summed across seeds. Accepted improvements and unique genomes are unknown.
Each winner scored 512/512 training bits and 256/256 held-out pairs
on [16,31]², disjoint from training on [0,15]². Repeats reuse the same
seeds and inputs. No exhaustive equivalence or Lean proof was tested.
Next check the identical source hash on ARM64 and compare per-seed counts.
