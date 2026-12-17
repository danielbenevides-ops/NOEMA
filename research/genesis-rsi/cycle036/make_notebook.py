"""Build the standalone notebook from the exact engine and archive in this tree."""
import json
from pathlib import Path

here = Path(__file__).resolve().parent
cells = []


def add(body, kind="code"):
    c = dict(cell_type=kind, metadata={}, source=body.strip().splitlines(True))
    if kind=="code":
        c.update(execution_count=None,outputs=[])
    cells.append(c)


add("""# NOEMA · Genesis 10×
Selecione um acelerador GPU no Kaggle e execute todas as células. Use apenas a cota gratuita disponível. O notebook usa até duas GPUs CUDA visíveis, requer CuPy e não usa o Modal, internet ou tokens. A ausência de GPU interrompe a execução. O limite de 20 minutos é verificado entre gerações e não desliga a sessão do Kaggle.

São 14 tarefas × 32 sementes, população de 20.480, 256 exemplos e até 96 gerações. Uma solução perfeita no treino encerra a busca e segue para validação em 65.536 pares. Resultados em /kaggle/working/genesis10x. Para retomar, conserve os arquivos JSON nessa pasta. Para repetir do zero, escolha uma pasta nova. Salve os resultados e encerre a sessão ao terminar.""","markdown")
add('''import time, json, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cupy as cp
devices = min(2, cp.cuda.runtime.getDeviceCount())
if not devices:
    raise RuntimeError("Ative uma GPU no Kaggle antes de iniciar.")
print([cp.cuda.runtime.getDeviceProperties(i)["name"] for i in range(devices)])''')
add((here/'engine.py').read_text())
archive = (here.parent/'cycle025/archive.txt').read_text()
add('archive_text = '+repr(archive)+'\n'+'''folder = Path("/kaggle/working/genesis10x")
folder.mkdir(exist_ok=True, parents=True)
archive = folder/"archive.txt"
archive.write_text(archive_text)
library = tables(archive)
jobs = [(task, seed) for seed in range(51001,51033) for task in range(14)]
signature = hashlib.sha256((KERNEL+archive_text+str(POPULATION)).encode()).hexdigest()
def result_file(task,seed):
    return folder/f"{signature[:12]}-{task}-{seed}.json"

def train(device):
    with cp.cuda.Device(device):
        evaluate, prepare = gpu_evaluator(library)
        probes = np.random.default_rng(36).integers(256,size=(32,24),dtype=np.uint8)
        keys = GRID[::31].copy()
        expected = np.stack([reference(g,keys,library) for g in probes])
        np.testing.assert_array_equal(evaluate(probes,keys),expected)
        goal = targets(12,keys[:256]).astype(np.int16)
        np.testing.assert_array_equal(prepare(keys[:256],goal)(probes),
            np.abs(expected[:,:256].astype(np.int16)-goal).sum(axis=1))
        stop = lambda: time.monotonic() >= deadline
        for task,seed in jobs[device::devices]:
            path = result_file(task,seed)
            if stop():
                break
            if path.exists():
                continue
            started = time.monotonic()
            row = evolve(seed,task,evaluate,library,stop,prepare=prepare)
            if row is None:
                break
            row.update(signature=signature, gpu=cp.cuda.runtime.getDeviceProperties(device)["name"].decode(),
                       seconds=time.monotonic()-started)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(row))
            tmp.replace(path)
            if task==13:
                print("GPU",device,"semente",seed,"concluída",flush=True)

deadline = time.monotonic()+20*60
with ThreadPoolExecutor(max_workers=devices) as pool:
    list(pool.map(train,range(devices)))''')
add('''rows = []
for task, seed in jobs:
    path = result_file(task,seed)
    if path.exists():
        r = json.loads(path.read_text())
        if (r["signature"],r["task"],r["seed"],r["population"]) != (signature,task,seed,20480):
            raise ValueError(path)
        rows.append(r)
(folder/"results.jsonl").write_text("".join(json.dumps(r)+"\\n" for r in rows))
print("Concluídos",len(rows),"de",len(jobs),"| Soluções exatas",sum(r["solved"] for r in rows))
print("Candidatos pontuados",sum(r["scored"] for r in rows))
print("Resultados salvos em",folder,"· Encerre a sessão após salvar a saída.")''')
doc=dict(nbformat=4,nbformat_minor=4,metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},cells=cells)
for cell in cells:
    if cell["cell_type"]=="code":
        compile("".join(cell["source"]),"notebook","exec")
(here/"Genesis_10x.ipynb").write_text(json.dumps(doc,ensure_ascii=False,indent=1)+"\n")
