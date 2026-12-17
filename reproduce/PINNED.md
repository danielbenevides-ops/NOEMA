# Cycle 3 — matched compiler replay, 2026-12-17

Hypothesis: the cycle 2 ordering persists with a common compiler version
and single-CPU affinity. Both hosts used Debian g++ 14.2.0-19, seed 8 for
seven randomized pairs, seeds 1–5 per run. Source SHA-256
575bc1d53e1d54c4d9f024e65185cfdacd0ba27bd0c135606934f55455277a50.
Both harness hashes and the source hash matched across hosts.
All 28 replays agreed per seed, including 58912 mutation evaluations per
replay and 256/256 held-out per seed. No accepted-improvement count.

| Host | Build | Internal median / worst ms | Process CPU median ms | Process wall median ms |
|---|---|---:|---:|---:|
| AMD EPYC 9V74 | -O3 | 106.598 / 110.910 | 109.749 | 111.320 |
| Oracle Neoverse-N1 | -O3 | 94.341 / 103.458 | 88.162 | 99.886 |
| AMD EPYC 9V74 | -O3 -march=native | 98.552 / 99.702 | 101.740 | 104.004 |
| Oracle Neoverse-N1 | -O3 -march=native | 80.684 / 83.785 | 83.533 | 87.859 |

Internal times sum five seed timers including held-out checks. Process CPU
uses child user + system time deltas. Process wall includes launch and output
capture. Both include initialization and exclude compilation. All samples
retained. CPU 0 on both hosts, selected by idle ticks over one second
(first eligible CPU if unavailable). Affinity limits migration but does not
reserve a core. One-minute load at start was 4.07 on ARM and 0.085 on x86.
Load reporting in virtual environments can differ. The ARM baseline's
worst process wall time reached 110.908 ms versus 88.511 ms maximum CPU.
Hardware, libraries, scheduling and virtualization still differ. Ordering
held in both builds. No isolated ISA effect or system-wide speedup follows.
Next replicate on idle hosts with multiple independent time windows.

## Reproduction

From root on each native Linux host with matching g++ on PATH, run
`python3 -m reproduce.pinned > replay.jsonl`. Preserve the JSONL under
the corresponding filenames below. The previous strict comparator is unchanged.

```sh
python3 -m reproduce.compare reproduce/pinned-x86.jsonl reproduce/pinned-arm.jsonl
python3 -m unittest reproduce.test_genesis reproduce.test_compare
/opt/noema/lean/bin/lean reproduce/Replay.lean
```

Five tests passed. Lean 4.12.0 compiled four theorems. The new
imperfectExhaustsBudget assumes normal loop termination and g ≤ 2000.
If score < 512, the negated guard forces g ≥ 2000, so 112g = 224000.
Axioms reported: propext, Classical.choice, Quot.sound. This proves a
Nat implication under stated hypotheses, not termination of compiled C++.

## ARM compiler provenance

System GCC 15.2 mismatched, and Ubuntu offered 14.3. Used a temporary
extraction from Debian trixie arm64, with no host installation. Verified
the stable release signature (41587F7DB8C774BCCF131416762F67A0B2C39DE4)
on the 2026-11-21 InRelease. Two other signatures lacked keys. Checked
Packages.xz SHA-256 5b9a010e6730e4019e90fcb81c92ad59f061955890d691b7d111637d3f8d3dab
and each package SHA-256 against that index. Extracted version 14.2.0-19
of g++-14-aarch64-linux-gnu, gcc-14-aarch64-linux-gnu, cpp-14-aarch64-linux-gnu,
libgcc-14-dev, libstdc++-14-dev and libstdc++6 with
`dpkg-deb -x pkg.deb gcc`. In that temporary directory:

```sh
ln -s aarch64-linux-gnu-g++-14 gcc/usr/bin/g++
export PATH="$PWD/gcc/usr/bin:$PATH"
export LD_LIBRARY_PATH="$PWD/gcc/usr/lib/aarch64-linux-gnu"
python3 -m reproduce.pinned > arm.jsonl
```

One standalone -O3 smoke run on ARM verified dynamic linkage before the
paired experiment and was excluded from the measured series.
