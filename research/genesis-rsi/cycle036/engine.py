"""Independent Genesis experiment. No network, SDK or GPU needed to import."""
import numpy as np

KERNEL = r"""
__device__ inline unsigned run_byte(const unsigned char* g, const unsigned char* table,
                                    unsigned k) {
    unsigned r[8] = {k >> 8, k & 255u, 0, 1, 0, 0, 0, 0};
    for (int j=0; j<24; j+=3) {
        unsigned op=g[j]%18, d=g[j+1]%8, a=r[d], b=r[g[j+2]%8];
        switch(op) {
            case 0: r[d]=a+b; break;
            case 1: r[d]=a^b; break;
            case 2: r[d]=a*b; break;
            case 3: r[d]=b; break;
            case 4: r[d]=a-b; break;
            case 5: r[d]=a&b; break;
            default: r[d]=table[((op-6)<<16)|((a&255)<<8)|(b&255)];
        }
    }
    return r[0]&255;
}

extern "C" __global__ void evaluate(const unsigned char* dna, const unsigned char* table,
                                   const unsigned short* inputs, unsigned char* out,
                                   int width, int size) {
    int i = blockDim.x * blockIdx.x + threadIdx.x;
    if (i < size) out[i] = run_byte(dna+24*(i/width),table,inputs[i%width]);
}

// One block per genome. Exactly 256 training cases, no divergent barriers.
extern "C" __global__ void score256(const unsigned char* dna, const unsigned char* table,
                                    const unsigned short* inputs, const unsigned char* goal,
                                    unsigned short* losses) {
    __shared__ unsigned part[256];
    int t = threadIdx.x;
    int d = int(run_byte(dna+24*blockIdx.x,table,inputs[t])) - int(goal[t]);
    part[t] = d < 0 ? -d : d;
    __syncthreads();
    for (int stride=128; stride; stride>>=1) {
        if (t < stride) part[t] += part[t+stride];
        __syncthreads();
    }
    if (!t) losses[blockIdx.x] = part[0]; // maximum 65280
}
"""

BASE_POPULATION = 2048
POPULATION = 10 * BASE_POPULATION
GRID = np.arange(65536, dtype=np.uint16)


def targets(task, keys):
    x, y = keys.astype(np.uint32) >> 8, keys.astype(np.uint32) & 255
    z = x*y+x+y
    return (x*y+x+y, x+y, x*y, 3*x+y, x*x+y*y, (x+y)^x, 2*x+y,
            x+3*y, x**4+y, x**4+y**4, z*z, x**8+y*y, x**8+y**4,
            z**4)[task].astype(np.uint8)


def reference(g, keys, library):
    r = [keys >> 8, keys & 255, np.zeros_like(keys), np.ones_like(keys)] + [np.zeros_like(keys)]*4
    for op, d, v in np.asarray(g).reshape(8, 3).tolist():
        op, d, v = op % (6+len(library)), d % 8, v % 8
        a, b = r[d], r[v]
        if op < 6:
            r[d] = (a+b, a^b, a*b, b, a-b, a&b)[op] & 255
        else:
            r[d] = library[op-6][(a << 8) | b].astype(np.uint16)
    return r[0].astype(np.uint8)


def tables(path):
    library = []
    for line in path.read_text().splitlines():
        n, dna = line.split()
        if not 0 <= int(n) <= len(library) or len(dna) != 48:
            raise ValueError("invalid archive")
        library.append(reference(np.frombuffer(bytes.fromhex(dna), np.uint8),
                                 GRID, library[:int(n)]))
    if len(library) != 12:
        raise ValueError("expected 12 entries")
    return np.stack(library)


def gpu_evaluator(library):
    import cupy as cp
    table = cp.asarray(library)
    kernel = cp.RawKernel(KERNEL, "evaluate")

    def evaluate(pop, keys):
        size = len(pop)*len(keys)
        out = cp.empty((len(pop), len(keys)), cp.uint8)
        kernel(((size+255)//256,), (256,), (cp.asarray(pop), table, cp.asarray(keys),
                                           out, np.int32(len(keys)), np.int32(size)))
        return out.get()
    score_kernel = cp.RawKernel(KERNEL, "score256")

    def prepare(keys, goal):
        if keys.shape != (256,) or goal.shape != (256,):
            raise ValueError("score256 requires 256 cases")
        inputs = cp.asarray(keys, dtype=cp.uint16)
        targets_gpu = cp.asarray(goal, dtype=cp.uint8)

        def score(pop):
            out = cp.empty(len(pop), cp.uint16)
            score_kernel((len(pop),), (256,), (cp.asarray(pop), table, inputs, targets_gpu, out))
            return out.get()
        return score

    return evaluate, prepare


def partition(shard, index):
    if shard not in range(3) or index < 0:
        raise ValueError("invalid partition")
    return index % 14, 40001 + 3*(index//14) + shard


def evolve(seed, task, evaluate, library, stop, count=POPULATION, generations=96, prepare=None):
    rng = np.random.default_rng(seed)
    keys = rng.integers(0, 65536, 256, dtype=np.uint16)
    goal = targets(task, keys).astype(np.int16)
    pop = rng.integers(0, 256, (count, 24), dtype=np.uint8)
    elite = count//8
    # The elite is copied in order. Its training set and scores are immutable.
    score = prepare(keys, goal) if prepare else None
    loss = np.empty(count, dtype=np.uint16)
    for step in range(generations):
        if stop():
            return None
        if score is None:
            pred = evaluate(pop, keys)
            loss[:] = np.abs(pred.astype(np.int16)-goal).sum(axis=1)
        else:
            first = elite if step else 0
            loss[first:] = score(pop[first:])
        order = np.argsort(loss, kind="stable")
        winner = pop[order[0]]
        if loss[order[0]] == 0 or step+1 == generations:
            break
        loss[:elite] = loss[order[:elite]]
        parents = pop[order[:elite]]
        children = parents[rng.integers(elite, size=count-elite)]
        children[np.arange(len(children)), rng.integers(24, size=len(children))] = rng.integers(
            256, size=len(children), dtype=np.uint8)
        pop = np.concatenate([parents, children])
    expected = reference(winner, GRID, library)
    if not np.array_equal(evaluate(winner[None, :], GRID)[0], expected):
        raise RuntimeError("CPU/GPU mismatch")
    correct = int(np.count_nonzero(expected == targets(task, GRID)))
    return dict(task=task, seed=seed, population=count, elite=elite,
                scored=count + step*(count-elite if prepare else count),
                dna=winner.tobytes().hex(), generations=step+1,
                training_loss=int(loss[order[0]]), correct=correct, solved=correct==65536)
