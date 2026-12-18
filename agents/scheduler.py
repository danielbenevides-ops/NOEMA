def schedule(tasks, agents, completed):
    used=set()
    assignments=[]
    for t in sorted(tasks,key=lambda t:(-t["priority"],t["id"])):
        if t["id"] in completed or t.get("claimed") or not set(t.get("deps",[]))<=completed: continue
        eligible=[a for a in agents if a["id"] not in used and a["available"] and set(t["skills"])<=set(a["skills"])]
        if not eligible: continue
        a=min(eligible,key=lambda a:(len(set(a["skills"])-set(t["skills"])),a["id"]))
        used.add(a["id"])
        assignments.append((t["id"],a["id"]))
    return assignments
