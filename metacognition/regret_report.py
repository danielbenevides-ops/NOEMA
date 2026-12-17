from metacognition.regret import archive, fit, decide, TARGETS, HELD_OUT, CAPS


def report():
    margin = fit()
    print(margin)
    for task in (*TARGETS, *HELD_OUT):
        rows = archive(task)
        for cap in CAPS:
            group = [r for r in rows if int(r["cap"]) == cap]
            if len(group) != 24 or len({r["seed"] for r in group}) != 24:
                raise ValueError("incomplete group")
            keep = reset = wins = losses = changes = fixed = learned = spent = basecost = 0
            for r in group:
                state = r["state"]
                k, z = int(r["keep"]), int(r["reset"])
                keep += k
                reset += z
                default = state.startswith("flat")
                action = decide(state, cap, margin)
                old, new = (k,z)[default], (k,z)[action]
                fixed += old
                learned += new
                wins += new > old
                losses += new < old
                changes += default != action
                basecost += int(r["reset_cost" if default else "keep_cost"])
                if task in HELD_OUT:
                    if new != int(r["exact"]) or action != int(r["chosen"]):
                        raise ValueError("replay mismatch")
                    spent += int(r["spent"])
                else:
                    spent += int(r["keep_cost"]) + int(r["reset_cost"])
            print(task, cap, keep, reset, fixed, learned, changes, wins, losses, basecost, spent)


def sensitivity():
    margin = fit()
    for task in HELD_OUT:
        delta = []
        for r in archive(task):
            m = margin.get(r["cap"] + r["state"], 0)
            if m == 1 and not r["state"].startswith("flat"):
                delta.append(int(r["reset"]) - int(r["keep"]))
        print(task, "exploratory changes, wins, losses", len(delta), delta.count(1), delta.count(-1))


if __name__ == "__main__":
    report()
    sensitivity()
