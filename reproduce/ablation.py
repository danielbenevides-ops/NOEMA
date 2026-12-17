"""Exploratory prefix analysis. Removing bonuses cannot delay stopping."""
from reproduce.check_hybrid import hybrid_row, load


def reduced(line, bonuses):
    _, g, hit, changes = hybrid_row(line)
    for step, check in enumerate(line.split("|")[1].split(), 4):
        generation = 4*step
        score, gain, diversity = map(int, check.split(","))
        values = (8*(gain>=8), 8*(score>=416), 4*(diversity>=8))
        patience = 8 + sum(values[i] for i in bonuses)
        last = max([0]+[j for j in changes if j<=generation])
        if generation-last >= patience:
            return generation, False, generation<g
    return g, hit, False


def main():
    lines = load()[-2]
    for name, bonuses in [("all", (0,1,2)), ("no_gain",(1,2)), ("no_gap",(0,2)),
                          ("no_diversity",(0,1)), ("no_bonuses",())]:
        rows = [reduced(line,bonuses) for line in lines]
        hits = sum(h for _,h,_ in rows)
        calls = sum(128+112*g for g,_,_ in rows)
        print(name,"earlier stops, hits, calls, calls per hit",
              sum(int(e) for _,_,e in rows),hits,calls,round(calls/hits,2))


if __name__ == "__main__":
    main()
