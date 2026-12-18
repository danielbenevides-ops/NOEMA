import unittest,json,tempfile,os
from github_sync import Sync
class Tests(unittest.TestCase):
    def test_live_snapshot(self):
        rows=json.load(open("pr_snapshot.json"))
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"db"); a=Sync(p); self.assertEqual(len(a.ingest(rows)),len(rows)); a.close()
            a=Sync(p); self.assertEqual(a.ingest(rows),[]); self.assertEqual(len(a.events()),len(rows)); a.close()
    def test_update(self):
        a=Sync(":memory:"); r=dict(number=1,updated_at="2026-01-01",state="open"); self.assertEqual(a.ingest([r]),[1]); self.assertEqual(a.ingest([dict(r,updated_at="2026-01-02",state="closed")]),[1]); self.assertEqual(a.ingest([r]),[]); self.assertEqual(len(a.events(1)),1); a.close()
    def test_atomic(self):
        a=Sync(":memory:")
        with self.assertRaises(ValueError): a.ingest([dict(number=1,updated_at="x"),dict(number=-1,updated_at="x")])
        self.assertEqual(a.events(),[]); a.close()
if __name__=="__main__": unittest.main()
