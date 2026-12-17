"""CPU-only check of the same bytecode at the full GPU batch size."""
from pathlib import Path
import ctypes
import json
import subprocess
import tempfile
import numpy as np
import engine as e

lib = e.tables(Path(__file__).resolve().parent.parent/'cycle025/archive.txt')
source = e.KERNEL.split('extern "C"')[0].replace('__device__','') + """
extern "C" void batch(const unsigned char* dna, const unsigned char* table,
                      const unsigned short* keys, unsigned char* out, int n, int width) {
    for(int i=0; i<n; ++i)
        for(int j=0; j<width; ++j)
            out[i*width+j]=run_byte(dna+i*24,table,keys[j]);
}
"""
with tempfile.TemporaryDirectory() as d:
    so = str(Path(d)/"check.so")
    subprocess.run(["g++","-shared","-fPIC","-O3","-x","c++","-","-o",so],
                   input=source.encode(),check=True)
    batch = ctypes.CDLL(so).batch
    batch.restype = None
    batch.argtypes = [ctypes.c_void_p]*4 + [ctypes.c_int]*2
    def evaluate(pop, keys):
        keys = np.ascontiguousarray(keys)
        out = np.empty((len(pop),len(keys)),np.uint8)
        batch(pop.ctypes.data,lib.ctypes.data,keys.ctypes.data,out.ctypes.data,len(pop),len(keys))
        return out

    def prepare(keys,goal):
        def score(pop):
            sizes.append(len(pop))
            return np.abs(evaluate(pop,keys).astype(np.int16)-goal).sum(axis=1).astype(np.uint16)
        return score

    for task in range(14):
        for opts in ({"count":2048}, {}):
            sizes = []
            row = e.evolve(40001,task,evaluate,lib,lambda:False,prepare=prepare,**opts)
            n = opts.get("count",20480)
            assert sizes == [n]+[n*7//8]*(row["generations"]-1)
            assert row["scored"] == sum(sizes)
            assert row["population"] == n and row["elite"] == n//8
            print(json.dumps(row))
