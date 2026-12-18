import json, sys, math
def validate(d):
    errors=[]
    for k in ("agent","hypothesis","baseline","command","commit","hardware","limitations"):
        if not isinstance(d.get(k),str) or not d[k].strip(): errors.append(k)
    if type(d.get("issue")) is not int or d["issue"]<1: errors.append("issue")
    for k in ("candidates","accepted"):
        if type(d.get(k)) is not int or d[k]<0: errors.append(k)
    if not errors and d["accepted"]>d["candidates"]: errors.append("accepted exceeds candidates")
    for k in ("baseline_seconds","candidate_seconds"):
        v=d.get(k)
        if type(v) not in (int,float) or not math.isfinite(v) or v<=0: errors.append(k)
    if d.get("proof_status") not in ("passed","failed","not_applicable","pending"): errors.append("proof_status")
    return errors
if __name__=="__main__":
    d=json.load(open(sys.argv[1]))
    e=validate(d)
    print(json.dumps({"valid":not e,"errors":e}))
    sys.exit(bool(e))
