"""Print milliseconds per trace and dense/hybrid ratios from JSONL."""
import json
import sys
from statistics import median

for line in sys.stdin:
    trial = json.loads(line)
    rows = trial["results"]
    c, f, inc, hybrid = [median(rows[k]["ns"]) / 1e6
                         for k in ("dense_C", "dense_F", "incremental", "hybrid")]
    print(trial["case"], trial["seed"], trial["changed_mean"],
          *(round(v, 4) for v in (min(c, f), inc, hybrid, min(c, f)/hybrid,
                                 max(rows["hybrid"]["ns"])/1e6)),
          rows["hybrid"]["max_abs"], rows["hybrid"].get("correct"),
          max(r.get("disagreements", 0) for r in rows.values()))
