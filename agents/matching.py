def matching(tasks,agents,completed):
    agents=sorted((a for a in agents if a["available"]),key=lambda a:a["id"])
    ready=sorted((t for t in tasks if t["priority"]>0 and t["id"] not in completed and not t.get("claimed") and set(t.get("deps",[]))<=completed),key=lambda t:(-t["priority"],t["id"]))
    skills=[set(a["skills"]) for a in agents]
    edges={t["id"]:[j for j,k in enumerate(skills) if set(t["skills"])<=k] for t in ready}
    owner={}
    def augment(t,seen):
        for j in edges[t]:
            if j in seen: continue
            seen.add(j)
            if j not in owner or augment(owner[j],seen):
                owner[j]=t
                return True
        return False
    for t in ready:
        augment(t["id"],set())
        if len(owner)==len(agents): break
    return sorted((t,agents[j]["id"]) for j,t in owner.items())
