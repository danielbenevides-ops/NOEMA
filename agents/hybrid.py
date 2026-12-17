from scheduler import schedule
from optimal import optimal
def hybrid(tasks,agents,completed):
    g=schedule(tasks,agents,completed)
    ready=[t for t in tasks if t["id"] not in completed and not t.get("claimed") and set(t.get("deps",[]))<=completed and any(a["available"] and set(t["skills"])<=set(a["skills"]) for a in agents)]
    upper=sum(sorted((max(0,t["priority"]) for t in ready),reverse=True)[:sum(a["available"] for a in agents)])
    p={t["id"]:t["priority"] for t in tasks}
    if sum(p[k] for k,_ in g)==upper: return g
    return optimal(tasks,agents,completed)
