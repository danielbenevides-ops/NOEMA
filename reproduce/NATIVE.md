# Native Genesis replay, issue #8, 2026-12-17

Hypothesis: both native Linux hosts reproduce the same per-seed outputs.
Source and harness at ee2764a69609abeda97a3818d25aa5acd3be24dd. Both JSONL files include the verified
SHA-256 of genesis/genesis.cpp. No VM services, permissions or shared checkout
were changed. An initial setup failed because the script started in /.
The successful ARM run staged only the source, harness and proof in a private
mktemp directory. The x86 run used bash reproduce/native.sh.

| Host | Compiler | Flags | Median ms | Worst ms |
|---|---|---|---:|---:|
| AMD EPYC 9V74 | GCC 14.2 | -O3 | 105.987 | 113.907 |
| Oracle ARM Neoverse-N1 | GCC 15.2 | -O3 | 89.086 | 89.833 |
| AMD EPYC 9V74 | GCC 14.2 | -O3 -march=native | 98.735 | 129.671 |
| Oracle ARM Neoverse-N1 | GCC 15.2 | -O3 -march=native | 84.562 | 85.715 |

Seven randomized pairs per host (order seed 8). Times sum internal timers for
seeds 1–5 including held-out evaluation and excluding initialization and build.
All 28 runs matched initial scores 336/330/356/343/330, final 512/512,
256/256 held-out per seed and 4144/17248/8512/13664/15344 mutations.
58912 evaluations per replay exclude 640 initial genomes. Accepted improvement
counts are unknown. Repetition reuses inputs. No exhaustive equivalence follows.

The strict comparison rejected the compiler mismatch as intended. The explicit
descriptive mode retains hash, platform, flags, trial and score checks.
Different compilers, CPUs and uncontrolled loads preclude an ISA-only inference.
Next repeat with matched toolchains on idle hosts.

## Commands from repository root

```sh
# Once per native host, keep output under the corresponding archive name.
python3 reproduce/genesis.py > replay.jsonl
python3 -m unittest reproduce.test_genesis reproduce.test_compare
python3 -m reproduce.compare --descriptive reproduce/x86_64.jsonl reproduce/arm64.jsonl
/opt/noema/lean/bin/lean reproduce/Replay.lean
```

Lean 4.12.0 dc2533473114 on aarch64 exited 0. Arithmetic over Nat only.
Each generation scores 128 − 16 = 112 mutations. The proof checks the
bound and exact recovery of generations from aligned counts, not the C++ loop.

```text
'Replay.validCount' depends on axioms: [propext, Classical.choice, Quot.sound]
'Replay.recoverGenerations' depends on axioms: [propext, Quot.sound]
'Replay.historicalTotal' does not depend on any axioms
```
