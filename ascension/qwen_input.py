"""Read the pinned GGUF v3 input tensors using the layout verified with gguf.py."""
import ctypes as c
import math
import struct

# Offsets are relative to the aligned data section, specific to the pinned GGUF.
def metadata(path):
    with path.open('rb') as f:
        if f.read(4) != b'GGUF':
            raise ValueError('expected GGUF')
        # Read metadata and offsets as in ascension/gguf.py.
        def scalar(fmt):
            return struct.unpack('<'+fmt, f.read(struct.calcsize('<'+fmt)))[0]

        def string():
            return f.read(scalar('Q')).decode()

        def value(t):
            if t == 8:
                return string()
            if t == 9:
                kind, size = scalar('I'), scalar('Q')
                for _ in range(size):
                    value(kind)
                return None
            return scalar({0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',
                           10:'Q',11:'q',12:'d'}[t])

        version, n, k = scalar('I'), scalar('Q'), scalar('Q')
        meta = {string(): value(scalar('I')) for _ in range(k)}
        tensors = {}
        for _ in range(n):
            name = string()
            dims = [scalar('Q') for _ in range(scalar('I'))]
            tensors[name] = dims, scalar('I'), scalar('Q')
        alignment = meta.get('general.alignment', 32)
        base = (f.tell()+alignment-1)//alignment*alignment
        return version, meta, tensors, base


def make_reader(path, lib):
    version, meta, tensors, base = metadata(path)
    with path.open('rb') as f:
        dims, kind, off = tensors['token_embd.weight']
        shape, norm_kind, norm_off = tensors['blk.0.attn_norm.weight']
        if (version, dims, kind, shape, norm_kind) != (3, [2048,151936], 14, [2048], 0):
            raise ValueError('unexpected GGUF layout')
        f.seek(base+norm_off)
        scale = struct.unpack('<2048f', f.read(8192))
    eps = meta['qwen2.attention.layer_norm_rms_epsilon']
    decode = c.CDLL(str(lib/'libggml-base.so')).dequantize_row_q6_K
    decode.argtypes = [c.c_void_p, c.POINTER(c.c_float), c.c_int64]
    decode.restype = None

    def read(token):
        if not 0 <= token < dims[1]:
            raise ValueError('token outside vocabulary')
        with path.open('rb') as f:
            f.seek(base+off+1680*token)
            buf = f.read(1680)
        if len(buf) != 1680:
            raise EOFError('short Q6_K row')
        x = (c.c_float*2048)()
        decode(buf, x, 2048)
        denom = math.sqrt(math.fsum(v*v for v in x)/2048 + eps)
        return [c.c_float(a*b/denom).value for a,b in zip(scale,x)]
    return read
