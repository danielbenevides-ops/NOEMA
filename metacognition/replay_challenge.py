"""Check selected outcomes and costs without reading test labels until after the run."""
import tempfile
from contextlib import ExitStack

from metacognition.challenge import CAP, RESERVED, Process, Search, build_pool, fit, read
from metacognition.learn import trial


def replay(task, model):
    actual = []
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d,task)
        for i in range(24):
            seed = 1000000 + 128*i
            seen = []

            def choose(state, remaining):
                seen.append(state)
                if len(seen) < 3:
                    return False
                vote = model.get(state,0) if len(seen)==3 else 0
                return vote > 0 if vote else state.startswith("flat")

            with ExitStack() as stack:
                w = Search(paths[0])
                stack.callback(w.close)
                v = Process(paths[1])
                stack.callback(v.close)
                r = trial(w,v,seed,CAP,"horizon",choose)
                actual.append((seed,seen[2] if len(seen)>=3 else "none",r[5],r[4]))
    expected = []
    for r in read(task):
        state = r["state"]
        reset = model[state]>0 if model.get(state) else state.startswith("flat")
        expected.append((int(r["seed"]),state,int(r["reset" if reset else "keep"]),
                         int(r["rc" if reset else "kc"])))
    if actual != expected:
        raise ValueError("live policy mismatch")
    print(task, len(actual), "matched")


if __name__ == "__main__":
    rule = fit("adaptive")
    for target in RESERVED:
        replay(target,rule)
