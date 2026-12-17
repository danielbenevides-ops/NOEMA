from matching import matching
from ledger import validate
from review_queue import review_queue
class Coordinator:
    def __init__(self):
        self.active={}
        self.completed=set()
    def plan(self,tasks,agents,budget):
        if type(budget) is not int or budget<0: raise ValueError("budget")
        busy=set(self.active.values())
        free=[a for a in agents if a["id"] not in busy]
        pending=[t for t in tasks if t["id"] not in self.active]
        proposed=matching(pending,free,self.completed)
        priorities={t["id"]:t["priority"] for t in pending}
        return sorted(proposed,key=lambda x:(-priorities[x[0]],x[0]))[:max(0,budget-len(self.active))]
    def dispatch(self,tasks,agents,budget):
        plan=self.plan(tasks,agents,budget)
        self.active.update(plan)
        return plan
    def finish(self,report,reviewed=False):
        errors=validate(report)
        if errors: raise ValueError(errors)
        task=report["issue"]
        if self.active.get(task)!=report["agent"]: raise ValueError("assignment mismatch")
        if not reviewed or report["proof_status"] not in ("passed","not_applicable"): raise ValueError("review required")
        del self.active[task]
        self.completed.add(task)
    def reviews(self,prs): return review_queue(prs)
