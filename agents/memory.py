import json, hashlib
class Memory:
    def __init__(self): self.records={}
    def add(self, claim, source, status, parents=()):
        if status not in ("hypothesis","reported","reproduced","refuted"): raise ValueError("status")
        if not claim.strip() or not source.strip(): raise ValueError("missing provenance")
        parents=sorted(set(parents))
        if any(p not in self.records for p in parents): raise ValueError("unknown parent")
        record=dict(claim=claim,source=source,status=status,parents=parents)
        key=hashlib.sha256(json.dumps(record,sort_keys=True).encode()).hexdigest()
        self.records[key]=record
        return key
    def usable(self,key):
        r=self.records[key]
        if r["status"]!="reproduced": return False
        if any(x["status"]=="refuted" and key in x["parents"] for x in self.records.values()): return False
        return all(self.usable(p) for p in r["parents"])
    def export(self): return json.dumps(self.records,sort_keys=True)
