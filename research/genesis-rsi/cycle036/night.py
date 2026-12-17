"""One-shot experiment. No schedule or production integration."""
import json
import time
import uuid
from pathlib import Path
import modal

HERE = Path(__file__).resolve().parent
app = modal.App("noema-genesis-036")
image = (modal.Image.from_registry("nvidia/cuda:12.6.3-devel-ubuntu22.04", add_python="3.11")
         .pip_install("numpy==2.3.5", "cupy-cuda12x==13.6.0")
         .add_local_file(HERE/"engine.py", "/root/engine.py")
         .add_local_file(HERE.parent/"cycle025/archive.txt", "/root/archive.txt"))
volume = modal.Volume.from_name("noema-genesis-036", create_if_missing=True)


@app.function(image=image, gpu="T4", max_containers=3, min_containers=0,
              scaledown_window=5, cpu=1, memory=2048, retries=0, startup_timeout=180, timeout=28800,
              block_network=True, volumes={"/results": volume})
def worker(shard: int, run_id: str, deadline: float):
    import sys
    sys.path.insert(0, "/root")
    import engine
    import cupy as cp
    if shard not in range(3) or uuid.UUID(run_id).hex != run_id:
        raise ValueError("invalid run")
    if deadline > time.time()+28800:
        raise ValueError("deadline exceeds eight hours")
    stop = lambda: time.time() >= deadline-20
    if stop():
        return {"shard": shard, "expired": True}
    lib = engine.tables(Path("/root/archive.txt"))
    evaluate, prepare = engine.gpu_evaluator(lib)
    # Exercise non-aligned batches and indexing before starting the search.
    import numpy as np
    probes = np.random.default_rng(36).integers(256, size=(32, 24), dtype=np.uint8)
    keys = engine.GRID[::31].copy()
    expected = np.stack([engine.reference(g, keys, lib) for g in probes])
    if not np.array_equal(evaluate(probes, keys), expected):
        raise RuntimeError("CUDA preflight failed")
    training = keys[:256].copy()
    goal = engine.targets(12, training).astype(np.int16)
    cpu_loss = np.abs(expected[:, :256].astype(np.int16)-goal).sum(axis=1)
    if not np.array_equal(prepare(training, goal)(probes), cpu_loss):
        raise RuntimeError("CUDA score mismatch")
    device = cp.cuda.runtime.getDeviceProperties(0)["name"].decode()
    path = Path("/results")/run_id/f"shard-{shard}"
    path.mkdir(parents=True, exist_ok=True)
    start = last = time.time()
    last_success = 0
    index = solved = 0
    pending = []

    def checkpoint():
        record = dict(population=engine.POPULATION, device=device, shard=shard, started=start, saved=time.time(),
                      deadline=deadline, completed=index, solved=solved, rows=pending,
                      stalled=index-last_success >= 140)
        tmp = path/"next.tmp"
        tmp.write_text(json.dumps(record)+"\n")
        tmp.replace(path/f"{index:09d}.json")
        volume.commit()
        pending.clear()

    # Flush and stop rather than burning the entire window without successes.
    while not stop() and index-last_success < 140:
        task, seed = engine.partition(shard, index)
        row = engine.evolve(seed, task, evaluate, lib, stop, prepare=prepare)
        if row is None:
            break
        pending.append(row)
        index += 1
        solved += int(row["solved"])
        if row["solved"]:
            last_success = index
        if index == 1 or time.time()-last >= 120 or len(pending) >= 512:
            checkpoint()
            last = time.time()
    if pending:
        checkpoint()
    return dict(run_id=run_id, shard=shard, completed=index, solved=solved, stalled=index-last_success >= 140)


