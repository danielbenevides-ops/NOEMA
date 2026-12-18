import csv
from pathlib import Path

for task, name in enumerate(("poly", "square", "xor")):
    cases = {}
    with Path(f"metacognition/learn_{name}.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["policy"] != "train"]
    if len(rows) != 288:
        raise ValueError(name)
    for r in rows:
        key, flag = bytes.fromhex(r["genome"]), int(r["exact"])
        if len(key) != 24 or flag not in (0, 1) or cases.setdefault(key, flag) != flag:
            raise ValueError(r)
    for key, flag in sorted(cases.items()):
        print(task, flag, *key)
