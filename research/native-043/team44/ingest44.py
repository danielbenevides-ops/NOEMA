"""Round-trip an aggregate cycle panel without retaining an experimental database."""
import json
import math
import tempfile
from pathlib import Path

from ledger44 import Ledger


def ingest(rows, path):
    expected = {(i, m) for i in range(4)
                for m in ("warm", "cold", "adaptive", "suffix", "online42")}
    keys = [(r["cycle"], r["method"]) for r in rows]
    if set(keys) != expected or len(keys) != len(expected):
        raise ValueError("missing, duplicate or unknown cycle/method")
    with Ledger(path) as db:
        if db.history():
            raise ValueError("requires an empty ledger")
        for r in sorted(rows, key=lambda r: (r["cycle"], r["method"])):
            name = f"mixed:{r['cycle']}:{r['method']}"
            db.append(name, "mixed", r["method"], r["hits"], r["n"], r["cpu_ms"])
        head, summary = db.head, db.summary()
    with Ledger(path) as db:
        if (db.head != head or db.summary() != summary or len(db.history()) != len(rows)
                or len(summary) != 5):
            raise RuntimeError("restart mismatch")
        for item in summary:
            group = [r for r in rows if r["method"] == item["method"]]
            if (item["episodes"] != 4 or item["hits"] != sum(r["hits"] for r in group)
                    or item["n"] != sum(r["n"] for r in group)
                    or not math.isclose(item["cpu_ms"], math.fsum(r["cpu_ms"] for r in group))):
                raise RuntimeError("summary mismatch")
    return {"restart_verified": True, "events": len(rows), "summary": summary}


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    data = json.loads((here / "cycles44.json").read_text())
    with tempfile.TemporaryDirectory(dir=here) as private:
        report = ingest(data, Path(private) / "cycles.db")
    print(json.dumps(report, sort_keys=True, indent=2, allow_nan=False))
