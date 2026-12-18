"""Run a bounded reference forward pass, retaining only statistics."""
import os
import subprocess
import sys

from qwen_input import metadata
from qwen_states import ROOT, DIGEST, LIB, request, main


def probe():
    path = ROOT/'blobs'/DIGEST.replace(':', '-')
    version, meta, tensors, base = metadata(path)
    if version != 3 or meta['qwen2.block_count'] != 36 or meta['qwen2.rope.freq_base'] != 1e6:
        raise ValueError('unexpected Qwen configuration')
    lines = []
    for name, (dims, kind, offset) in tensors.items():
        if name.startswith(('blk.', 'token_embd.', 'output_norm.')):
            lines.append(f'{name} {kind} {base+offset} {dims[0]} {dims[1] if len(dims)>1 else 1}')
    prefix = str(len(lines))+'\n'+'\n'.join(lines)+'\n'
    cases = [('repeat', ' echo'*6), ('code', 'def add(a,b):'), ('pt', 'A memória é importante.')]
    if sys.argv[1:] not in ([], ['--blocks'], ['--adaptive'], ['--native'], ['--holdout']):
        raise ValueError('unknown replay option')
    benchmark = sys.argv[1:] != []
    if benchmark:
        cases = [('echo', ' echo'*16), ('python', 'def square(x): return x * x + 1'),
                 ('portuguese', 'O modelo aprende com exemplos diferentes.'),
                 ('numbers', '1, 2, 3, 5, 8'), ('pattern', ' foo bar'*7)]
    if sys.argv[1:] == ['--adaptive']:
        cases.extend([('mixed', ' go'*5 + ' stop'*5), ('newcode', 'for i in range(8): print(i*i)')])
    if sys.argv[1:] == ['--native']:
        cases = [('echo', ' echo'*16), ('sequence', ' red blue green white'*4)]
    if sys.argv[1:] == ['--holdout']:
        cases = [('mixed', ' go'*8+' stop'*8), ('code', 'def squared_distance(a, b): return sum((x-y)**2 for x,y in zip(a,b))')]
    for name, prompt in cases:
        ids = request('/tokenize', {'content':prompt, 'add_special':False})['tokens']
        content = prompt
        if sys.argv[1:] == ['--holdout']:
            ids = ids[:16]
            content = ids
        ref = request('/embedding', {'content':content})[0]['embedding']
        if not 2 <= len(ids) <= 16 or len(ids) != len(ref) or any(len(v)!=2048 for v in ref):
            raise ValueError('unaligned runtime output')
        data = prefix + str(len(ids))+' '+' '.join(map(str, ids))+'\n'
        data += ' '.join(str(x) for v in ref for x in v)
        subprocess.run(['./layers', str(path), name] + ([sys.argv[1][2:]] if benchmark else []), input=data, text=True, check=True,
                       env={'LD_LIBRARY_PATH':str(LIB), 'PATH':os.defpath})


if __name__ == '__main__':
    main(probe)
