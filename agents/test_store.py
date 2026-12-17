import unittest,tempfile,os,concurrent.futures
from store import Store
class Tests(unittest.TestCase):
    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"db"); a=Store(p); self.assertTrue(a.claim(1,"a",5)); a.close()
            b=Store(p); self.assertEqual(b.snapshot(),[(1,"a","active")]); self.assertFalse(b.claim(1,"b",5)); b.close()
    def test_concurrent(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"db"); Store(p).close()
            def claim(i):
                a=Store(p)
                try: return a.claim(i,str(i),5)
                finally: a.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as e: self.assertEqual(sum(e.map(claim,range(50))),5)
    def test_agent_and_finish(self):
        a=Store(":memory:"); self.assertTrue(a.claim(1,"a",5)); self.assertFalse(a.claim(2,"a",5)); self.assertFalse(a.finish(1,"b")); self.assertTrue(a.finish(1,"a")); self.assertTrue(a.claim(2,"a",5)); a.close()
if __name__=="__main__": unittest.main()
