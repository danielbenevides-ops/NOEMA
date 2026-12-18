import sqlite3,json,hashlib
from memory import Memory
class ScientificMemory:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10)
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS knowledge(id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
    def load(self):
        m=Memory()
        for key,payload in self.db.execute("SELECT id,payload FROM knowledge"):
            r=json.loads(payload)
            if hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()!=key: raise ValueError("corrupt record")
            m.records[key]=r
        return m
    def add(self,claim,source,status,parents=()):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            m=self.load()
            key=m.add(claim,source,status,parents)
            self.db.execute("INSERT OR IGNORE INTO knowledge VALUES(?,?)",(key,json.dumps(m.records[key],sort_keys=True)))
            return key
    def usable(self,key): return self.load().usable(key)
    def close(self): self.db.close()
