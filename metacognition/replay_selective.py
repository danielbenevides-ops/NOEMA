"""Run the frozen selective policy without exposing either outcome."""
import tempfile
from contextlib import ExitStack
from metacognition.selective import HELD_OUT, Search, Process, build_pool, rows, train, trial, CAP


def replay():
    rules = {k:train(k, True) for k in (2,3)}
    for task in HELD_OUT:
        hits = 0
        with tempfile.TemporaryDirectory() as d:
            paths = build_pool(d, task)
            for depth in (2,3):
                for row in rows(task,depth):
                    seen = []

                    def decide(state, left):
                        seen.append(state)
                        if len(seen) < depth:
                            return False
                        if len(seen) == depth and rules[depth][state]:
                            return rules[depth][state] > 0
                        return state.startswith("flat")

                    with ExitStack() as stack:
                        w = Search(paths[0])
                        stack.callback(w.close)
                        v = Process(paths[1])
                        stack.callback(v.close)
                        actual = trial(w,v,int(row["seed"]),CAP,"horizon",decide)
                    state = seen[depth-1] if len(seen) >= depth else "none"
                    move = rules[depth][state]
                    reset = move > 0 if move else state.startswith("flat")
                    expected = (row["state"],int(row["reset" if reset else "keep"]),
                                int(row["rc" if reset else "kc"]))
                    if (state,actual[5],actual[4]) != expected:
                        raise ValueError("replay mismatch")
                    hits += actual[5]
        print(task, hits)


if __name__ == "__main__":
    replay()
