from functools import lru_cache
def optimal(tasks, agents, completed):
    tasks=sorted((t for t in tasks if t["id"] not in completed and not t.get("claimed") and set(t.get("deps",[]))<=completed),key=lambda t:t["id"])
    agents=sorted((a for a in agents if a["available"]),key=lambda a:a["id"])
    masks=[sum(1<<j for j,a in enumerate(agents) if set(t["skills"])<=set(a["skills"])) for t in tasks]
    @lru_cache(None)
    def solve(i,used):
        if i==len(tasks): return (0,())
        best=solve(i+1,used)
        for j,a in enumerate(agents):
            bit=1<<j
            if masks[i]&bit and not used&bit:
                score,rest=solve(i+1,used|bit)
                candidate=(score+tasks[i]["priority"],((tasks[i]["id"],a["id"]),)+rest)
                if candidate[0]>best[0]: best=candidate
        return best
    return list(solve(0,0)[1])
