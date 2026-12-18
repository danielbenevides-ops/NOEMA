import sqlite3,json,secrets,time
class Mailbox:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10)
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, sender TEXT NOT NULL, recipient TEXT NOT NULL, payload TEXT NOT NULL, token TEXT, expiry REAL, done INTEGER NOT NULL DEFAULT 0)")
    def send(self,sender,recipient,payload):
        with self.db:
            return self.db.execute("INSERT INTO messages(sender,recipient,payload) VALUES(?,?,?)",(sender,recipient,json.dumps(payload,allow_nan=False))).lastrowid
    def receive(self,recipient,lease=60,now=None):
        if not 0<lease<=3600: raise ValueError("lease")
        now=time.time() if now is None else now
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT id,sender,payload FROM messages WHERE recipient=? AND done=0 AND (token IS NULL OR expiry<=?) ORDER BY id LIMIT 1",(recipient,now)).fetchone()
            if row is None: return None
            token=secrets.token_hex(16)
            self.db.execute("UPDATE messages SET token=?,expiry=? WHERE id=?",(token,now+lease,row[0]))
            return dict(id=row[0],sender=row[1],payload=json.loads(row[2]),token=token)
    def ack(self,recipient,id,token,now=None):
        now=time.time() if now is None else now
        with self.db:
            return self.db.execute("UPDATE messages SET done=1 WHERE recipient=? AND id=? AND token=? AND done=0 AND expiry>?",(recipient,id,token,now)).rowcount==1
    def close(self): self.db.close()
