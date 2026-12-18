"""Offline token-state diagnostic. Run from an empty private temporary folder."""
import http.client
import json
import math
import os
from pathlib import Path
import socket
import subprocess
import time

LIB = Path('/opt/noema/infer/lib/ollama')
ROOT = Path('/var/lib/noema-ai/.ollama/models')
DIGEST = 'sha256:4a188102020e9c9530b687fd6400f775c45e90a0d7baafe65bd0a36963fbb7ba'
PROMPTS = {
    'repeat': ' echo' * 32,
    'code': 'def squared_distance(a, b):\n    return sum((x-y)**2 for x, y in zip(a,b))\n',
    'pt': 'A memória de curto prazo preserva a ordem dos símbolos enquanto o sistema processa a sequência.',
    'math': 'Find the next three numbers and explain the rule: 1, 1, 2, 3, 5, 8, 13, 21.',
}


def request(path, data=None):
    conn = http.client.HTTPConnection('localhost')
    conn.sock = socket.socket(socket.AF_UNIX)
    conn.sock.settimeout(45)
    try:
        conn.sock.connect('state.sock')
        conn.request('POST' if data else 'GET', path, json.dumps(data) if data else None,
                     {'Content-Type': 'application/json'})
        response = conn.getresponse()
        payload = json.load(response)
        if response.status != 200:
            raise RuntimeError(response.status)
        return payload
    finally:
        conn.close()


def measure(name, vectors):
    if len(vectors) < 2 or any(len(x) != 2048 or not all(map(math.isfinite, x))
                               for x in vectors):
        raise ValueError('expected multiple finite token vectors of width 2048')
    rows = []
    for a, b in zip(vectors, vectors[1:]):
        delta = [abs(x-y) for x, y in zip(a, b)]
        rows.append([sum(d != 0 for d in delta), sum(d > .001 for d in delta),
                     math.hypot(*delta)/math.hypot(*b)])
    return dict(prompt=name, tokens=len(vectors), transitions=rows)


def main(probe=None):
    manifest = json.loads((ROOT/'manifests/registry.ollama.ai/library/qwen2.5-coder/3b').read_text())
    if manifest['layers'][0]['digest'] != DIGEST:
        raise ValueError('different model')
    cmd = [str(LIB/'llama-server'), '-m', str(ROOT/'blobs'/DIGEST.replace(':', '-')),
           '--host', './state.sock', '--embedding', '--pooling', 'none',
           '--embd-normalize', '-1', '-c', '512', '-np', '1', '-t', '2',
           '-tb', '2', '-ngl', '0', '--no-warmup']
    with open('runtime.log', 'x') as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=log,
                                env={'LD_LIBRARY_PATH': str(LIB), 'PATH': os.defpath})
        try:
            for _ in range(150):
                if proc.poll() is not None:
                    raise RuntimeError('runtime exited')
                try:
                    if request('/health').get('status') == 'ok':
                        break
                except (OSError, RuntimeError):
                    time.sleep(.2)
            else:
                raise TimeoutError('model load')
            if probe is not None:
                return probe()
            for name, prompt in PROMPTS.items():
                vectors = request('/embedding', {'content': prompt})[0]['embedding']
                print(json.dumps(measure(name, vectors)), flush=True)
            from qwen_input import make_reader
            read = make_reader(ROOT/'blobs'/DIGEST.replace(':', '-'), LIB)
            for name, prompt in PROMPTS.items():
                tokens = request('/tokenize', {'content': prompt, 'add_special': False})['tokens']
                print(json.dumps(measure(name+'_input', [read(t) for t in tokens])), flush=True)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == '__main__':
    main()
