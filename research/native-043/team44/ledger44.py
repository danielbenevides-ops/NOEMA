"""Persistent Native 0.44 experiment memory. Only scalar aggregates and opaque IDs.

Each event points to an earlier event. A rollback moves the active head without
deleting history. Use one fresh event ID per independent measured episode.
Only pool a family and method when their protocol and costs are comparable.
"""
import math
import re
import sqlite3


# The newest movement records the currently active branch.
_LINEAGE = """
WITH RECURSIVE active(id) AS (
    SELECT (SELECT head FROM moves ORDER BY turn DESC LIMIT 1)
    UNION ALL
    SELECT e.parent FROM episodes e JOIN active a ON e.id = a.id
)
"""


class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level="IMMEDIATE")
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS episodes(
            id INTEGER PRIMARY KEY, parent INTEGER NOT NULL,
            event TEXT UNIQUE NOT NULL, family TEXT NOT NULL, method TEXT NOT NULL,
            hits INTEGER NOT NULL, n INTEGER NOT NULL, cpu_ms REAL NOT NULL,
            CHECK(parent >= 0 AND parent < id),
            CHECK(n > 0 AND hits BETWEEN 0 AND n AND cpu_ms >= 0)
        );
        CREATE TABLE IF NOT EXISTS moves(
            turn INTEGER PRIMARY KEY, head INTEGER NOT NULL,
            action TEXT NOT NULL, utc TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.db.close()

    @property
    def head(self):
        row = self.db.execute("SELECT head FROM moves ORDER BY turn DESC LIMIT 1").fetchone()
        return row[0] if row else 0

    def append(self, event, family, method, hits, n, cpu_ms):
        for name in (event, family, method):
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}", name):
                raise ValueError("use a short opaque identifier")
        if type(n) is not int or type(hits) is not int or not 0 <= hits <= n or n <= 0:
            raise ValueError("invalid counts")
        if type(cpu_ms) not in (int, float) or not math.isfinite(cpu_ms) or cpu_ms < 0:
            raise ValueError("invalid CPU cost")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute("""
                INSERT INTO episodes(parent,event,family,method,hits,n,cpu_ms)
                VALUES(?,?,?,?,?,?,?)
            """, (self.head, event, family, method, hits, n, cpu_ms))
            self.db.execute("INSERT INTO moves(head,action) VALUES(?, 'append')",
                            (row.lastrowid,))
            return row.lastrowid

    def rollback(self, target):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if type(target) is not int or (target != 0 and not self.db.execute(
                _LINEAGE + "SELECT 1 FROM active WHERE id=?", (target,)
            ).fetchone()):
                raise ValueError("unknown ancestor")
            self.db.execute("INSERT INTO moves(head,action) VALUES(?, 'rollback')", (target,))
        return target

    def history(self):
        return [dict(r) for r in self.db.execute("""
            SELECT turn,utc,action,head,event,parent,family,method,hits,n,cpu_ms
            FROM moves LEFT JOIN episodes ON id=head ORDER BY turn
        """)]

    def summary(self):
        return [dict(r) for r in self.db.execute(_LINEAGE + """
            SELECT family,method,count(*) AS episodes,sum(hits) AS hits,sum(n) AS n,
                   total(hits)/sum(n) AS accuracy,total(cpu_ms) AS cpu_ms,
                   total(cpu_ms)/sum(n) AS cpu_ms_per_item
            FROM episodes JOIN active USING(id)
            GROUP BY family,method ORDER BY family,method
        """)]
