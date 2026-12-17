# NOEMA — Formal optimization experimental archive

Snapshot from isolated Oracle workspace. 18 Lean sources, 51 C++ sources, 11 include files, 5 Python scripts and 109 raw text logs. JSON archives map original filenames to their complete text. Restore into a separate directory using Python:

```python
import json
from pathlib import Path
out = Path("restored")
out.mkdir(exist_ok=True)
for archive in Path(".").glob("*.json"):
    for name, content in json.loads(archive.read_text()).items():
        (out / name).write_text(content)
```

Lean sources may require the shared NOEMA imports (LEAN_PATH=/opt/noema/work). C++ experiments use g++ -O3 -std=c++17; constexpr tables may require -fconstexpr-ops-limit=300000000. resetneon.cpp targets ARM64. pext4.cpp was not run (BMI2 unavailable). Some experimental variants were rejected; this is an archive, not a release.

## Reported results
- Shift4Byte: 4.243x median against original branch-based permutation reference.
- Heterogeneous: 13.956x against switch reference, 2.751x against optimized transition-table reference.
- ResetNEON: 3.568x against optimized reference; workload includes reset operations.
- 29 principal theorem claims accumulated across cycles, not 29 independent files; proof coverage does not establish C++ implementation equivalence.
- 4/7 checklist items experimentally achieved in scoped workloads; 5x and 10x against optimized reference and integral Lean certification remain open.
- Tables built at C++ compile time; runtime benchmarks exclude compiler cost. Repeated timing is not a cold-process startup benchmark.
- Executables and binary policy snapshots not included in this text archive. Some benchmark results were emitted only in tool output, not saved as raw logs.

No changes to main or other agents' files.
