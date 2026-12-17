"""Post-selection diagnostic on repository text, independent of the selector."""
import json
from pathlib import Path

import numpy as np

from differential import fit_sequence
from multiscale import build
from spectral import WIDTH, initialization


def probe(row):
    seed = row["test_seed"]
    raw, _ = initialization(seed)
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[2])
    embed = rng.normal(size=(256, WIDTH)).astype('f')
    data = [np.frombuffer(Path(p).read_bytes(), dtype=np.uint8)
            for p in ("README.md", "ROADMAP.md")]
    counts = {}
    for mode, (code, scale) in row["chosen"].items():
        genome = code, tuple(scale) if isinstance(scale, list) else scale
        out, states, labels = fit_sequence(embed, build(raw, genome), *data)
        scores = states @ out.T
        if not np.isfinite(scores).all():
            raise ArithmeticError("nonfinite byte scores")
        counts[mode] = int(sum(scores.argmax(axis=1) == labels))
    return dict(seed=seed, n=len(labels), correct=counts)


if __name__ == "__main__":
    for line in Path(__file__).with_name("multiscale.jsonl").read_text().splitlines():
        print(json.dumps(probe(json.loads(line))))
