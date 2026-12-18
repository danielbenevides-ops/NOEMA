import sqlite3
class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10)
        self.db.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, agent TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('active','done')))")
        self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS busy_agent ON tasks(agent) WHERE state='active'")
        self.db.commit()
    def claim(self,task,agent,budget):
        if type(budget) is not int or budget<0: raise ValueError("budget")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.db.execute("SELECT count(*) FROM tasks WHERE state='active'").fetchone()[0]>=budget: return False
            try: self.db.execute("INSERT INTO tasks VALUES (?,?,'active')",(task,agent))
            except sqlite3.IntegrityError: return False
            return True
    def finish(self,task,agent):
        with self.db:
            return self.db.execute("UPDATE tasks SET state='done' WHERE id=? AND agent=? AND state='active'",(task,agent)).rowcount==1
    def snapshot(self):
        return self.db.execute("SELECT id,agent,state FROM tasks ORDER BY id").fetchall()
    def close(self): self.db.close()
