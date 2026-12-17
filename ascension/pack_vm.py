"""Export nonzero recurrent weights for a frozen multiscale controller."""
import json
import sys
from pathlib import Path

from multiscale import build
from spectral import initialization

row = json.loads(Path(__file__).with_name('multiscale.jsonl').read_text().splitlines()[0])
raw, _ = initialization(row['test_seed'])
code, pair = row['chosen']['joint']
w = build(raw, (code, tuple(pair)))
assert (w != 0).sum() == 3072
sys.stdout.buffer.write(w[w != 0].astype('<f4').tobytes())
