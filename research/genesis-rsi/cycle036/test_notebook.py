"""Exercise two-device scheduling and resume with the C++ host evaluator."""
import contextlib
import json
import runpy
import tempfile
import time
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

here = Path(__file__).resolve().parent
doc = json.loads((here/"Genesis_10x.ipynb").read_text())
code = ["".join(c["source"]) for c in doc["cells"] if c["cell_type"]=="code"]
for cell in code:
    compile(cell, "cell", "exec")
assert code[1] == (here/"engine.py").read_text().strip()
with tempfile.TemporaryDirectory() as tmp:
    with contextlib.redirect_stdout(None):
        host = runpy.run_path(str(here/"test_scale.py"))
    cp = SimpleNamespace(cuda=SimpleNamespace(Device=lambda i:contextlib.nullcontext(),
        runtime=SimpleNamespace(getDeviceProperties=lambda i:{"name":b"SIMULATED"})))
    devices = 2
    exec(code[1])
    gpu_evaluator = lambda lib: (host["evaluate"],host["prepare"])
    exercise = code[2].replace('/kaggle/working/genesis10x',tmp).replace('51033','51002')
    exec(exercise)
    exec(code[3])
    assert len(rows)==14 and len({r["task"] for r in rows})==14
    before = rows
    exec(exercise)
    exec(code[3])
    assert rows == before
    print("PASS simulated two-device scheduling and checkpoint resume")
