"""Run the existing propose function in isolation, with deterministic batch."""
import ast
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

from awareness.controller import Controller

def check(source):
    func, = [f for f in ast.parse(source).body
             if isinstance(f, ast.FunctionDef) and f.name == 'propose']
    def batch(jobs, n, count, msg):
        return [{'word': 'A'}, {'word': 'A'}, {'word': 'B'}, {}]
    scope = dict(batch=batch, json=json, os=os)
    exec(compile(ast.Module(body=[func], type_ignores=[]), 'propose', 'exec'), scope)
    agent = SimpleNamespace(propose=scope['propose'])
    c = Controller()
    with tempfile.TemporaryDirectory() as tmp:
        for n, expected in enumerate(['A','B','B']):
            directory = Path(tmp) / str(n)
            directory.mkdir()
            d = c.propose(agent, directory, n, 'test')
            assert d.focus == ('A','B') and d.action == expected
            assert len(json.loads((directory/'agents.json').read_text())) == 4
            print(n, d.action, round(d.confidence, 4))
            c.resolve(d, d.action == 'B')

if __name__ == '__main__':
    check(Path(sys.argv[1]).read_text())
