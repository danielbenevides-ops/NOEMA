import sqlite3,json
class Sync:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10)
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS prs(number INTEGER PRIMARY KEY, updated TEXT NOT NULL, payload TEXT NOT NULL)")
            self.db.execute("CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, number INTEGER NOT NULL, payload TEXT NOT NULL)")
    def ingest(self,rows):
        changes=[]
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            for row in rows:
                n=row["number"]; updated=row["updated_at"]
                if type(n) is not int or n<=0: raise ValueError("number")
                payload=json.dumps(row,sort_keys=True,allow_nan=False)
                old=self.db.execute("SELECT updated,payload FROM prs WHERE number=?",(n,)).fetchone()
                if old and (old[0]>updated or old[1]==payload): continue
                self.db.execute("INSERT INTO prs VALUES(?,?,?) ON CONFLICT(number) DO UPDATE SET updated=excluded.updated,payload=excluded.payload",(n,updated,payload))
                self.db.execute("INSERT INTO events(number,payload) VALUES(?,?)",(n,payload))
                changes.append(n)
        return changes
    def events(self,after=0):
        return [(i,json.loads(p)) for i,p in self.db.execute("SELECT id,payload FROM events WHERE id>? ORDER BY id",(after,))]
    def close(self): self.db.close()
