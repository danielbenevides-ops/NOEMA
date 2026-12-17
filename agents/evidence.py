def assess(reports):
    result=[]
    for r in reports:
        gains=r["ratios"]
        if not gains or any(x<=0 for x in gains): raise ValueError("invalid ratios")
        result.append(dict(id=r["id"],worst=min(gains),best=max(gains),decision="reject_universal" if min(gains)<1 else "review",independent=bool(r.get("independent",False))))
    return result
