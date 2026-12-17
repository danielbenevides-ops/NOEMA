import sqlite3
import tempfile
import unittest
from pathlib import Path

from ledger44 import Ledger


class TestLedger(unittest.TestCase):
    def test_restart_rollback_branch(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
            path = Path(folder) / "episodes.db"
            with Ledger(path) as db:
                a = db.append("e1", "f", "cold", 1, 2, 8)
                b = db.append("e2", "f", "cold", 8, 8, 2)
            with Ledger(path) as db:
                self.assertEqual(db.head, b)
                self.assertEqual(db.summary()[0]["accuracy"], 0.9)
                self.assertEqual(db.summary()[0]["cpu_ms_per_item"], 1)
                db.rollback(a)
            with Ledger(path) as db:
                self.assertEqual(db.head, a)
                db.append("e3", "f", "warm", 2, 2, 5)
                self.assertEqual([r["accuracy"] for r in db.summary()], [0.5, 1])
                with self.assertRaises(ValueError):
                    db.rollback(b)
                self.assertEqual(len(db.history()), 4)
                db.rollback(0)
                self.assertEqual(db.summary(), [])
                self.assertEqual(len(db.history()), 5)

    def test_invalid(self):
        with Ledger(":memory:") as db:
            db.append("a", "f", "m", 1, 2, 1)
            with self.assertRaises(sqlite3.IntegrityError):
                db.append("a", "f", "m", 1, 2, 1)
            for args in [(1, 0, 2), (9, 3, 0), (1, 1, float("nan")), (0, 1, -1)]:
                with self.assertRaises(ValueError):
                    db.append("b", "f", "m", *args)
            self.assertEqual(len(db.history()), 1)

    def test_atomic(self):
        with Ledger(":memory:") as db:
            db.db.execute("""CREATE TRIGGER fail BEFORE INSERT ON moves
                             BEGIN SELECT RAISE(ABORT, 'interrupt'); END""")
            with self.assertRaises(sqlite3.IntegrityError):
                db.append("a", "f", "m", 1, 1, 2)
            self.assertEqual(db.head, 0)
            self.assertEqual(db.db.execute("SELECT count(*) FROM episodes").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
