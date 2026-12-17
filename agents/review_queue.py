def review_queue(prs):
    seen=set()
    queue=[]
    for p in sorted(prs,key=lambda x:x["number"]):
        if p["number"] in seen: raise ValueError("duplicate PR")
        seen.add(p["number"])
        if p["state"]!="open": continue
        tags=set(p.get("topics",[]))
        overlap=[q["number"] for q in queue if tags & set(q["topics"])]
        queue.append(dict(number=p["number"],topics=sorted(tags),related=overlap,review="pending"))
    return queue
