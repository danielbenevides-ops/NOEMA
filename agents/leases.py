import sqlite3,secrets,time
class Leases:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10)
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS leases(task INTEGER PRIMARY KEY, agent TEXT NOT NULL, token TEXT NOT NULL, expiry REAL NOT NULL, done INTEGER NOT NULL DEFAULT 0)")
    def claim(self,task,agent,ttl=60,now=None):
        if not 0<ttl<=3600: raise ValueError("ttl")
        now=time.time() if now is None else now
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.db.execute("SELECT 1 FROM leases WHERE agent=? AND done=0 AND expiry>?",(agent,now)).fetchone(): return None
            token=secrets.token_hex(16)
            n=self.db.execute("INSERT INTO leases VALUES(?,?,?,?,0) ON CONFLICT(task) DO UPDATE SET agent=excluded.agent,token=excluded.token,expiry=excluded.expiry WHERE leases.done=0 AND leases.expiry<=?",(task,agent,token,now+ttl,now)).rowcount
            return token if n else None
    def heartbeat(self,task,token,ttl=60,now=None):
        if not 0<ttl<=3600: raise ValueError("ttl")
        now=time.time() if now is None else now
        with self.db:
            return self.db.execute("UPDATE leases SET expiry=max(expiry,?) WHERE task=? AND token=? AND done=0 AND expiry>?",(now+ttl,task,token,now)).rowcount==1
    def finish(self,task,token,now=None):
        now=time.time() if now is None else now
        with self.db:
            return self.db.execute("UPDATE leases SET done=1 WHERE task=? AND token=? AND done=0 AND expiry>?",(task,token,now)).rowcount==1
    def close(self): self.db.close()
