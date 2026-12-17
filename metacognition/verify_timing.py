"""Execute the two exploratory specialists, checking the paired replay."""
import tempfile
from contextlib import ExitStack
from metacognition.timing_policy import HELD_OUT, Search, Process, build_pool, groups, trial, fit
from metacognition.timing_summary import replay


def verify():
    rules = {t:fit(groups(t)) for t in ("square","xor")}
    for task in HELD_OUT:
        with tempfile.TemporaryDirectory() as directory:
            paths = build_pool(directory,task)
            for i,g in enumerate(groups(task)):
                with ExitStack() as stack:
                    w = Search(paths[0])
                    stack.callback(w.close)
                    v = Process(paths[1])
                    stack.callback(v.close)
                    for rule in rules.values():
                        actual = trial(w,v,int(g["0"]["seed"]),rule)
                        ref = replay(g,rule)
                        if actual[:3] != [int(ref[k]) for k in ("hit","spent","first")]:
                            raise ValueError((task,i))
            print(task,"48 matched")


if __name__ == "__main__":
    verify()
