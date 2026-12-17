import unittest,tempfile,os,concurrent.futures
from leases import Leases
class Tests(unittest.TestCase):
    def test_recovery(self):
        a=Leases(":memory:"); x=a.claim(1,"a",10,0); self.assertIsNone(a.claim(1,"b",10,9)); y=a.claim(1,"b",10,10); self.assertTrue(y); self.assertFalse(a.finish(1,x,11)); self.assertFalse(a.heartbeat(1,x,10,11)); self.assertTrue(a.finish(1,y,11)); self.assertIsNone(a.claim(1,"c",10,30)); a.close()
    def test_heartbeat(self):
        a=Leases(":memory:"); x=a.claim(1,"a",10,0); self.assertTrue(a.heartbeat(1,x,10,5)); self.assertIsNone(a.claim(1,"b",10,10)); self.assertIsNone(a.claim(2,"a",10,10)); self.assertFalse(a.heartbeat(1,x,10,15)); a.close()
    def test_concurrent_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"db"); a=Leases(p); a.claim(1,"a",10,0); a.close()
            def claim(i):
                a=Leases(p)
                try: return bool(a.claim(1,str(i),10,10))
                finally: a.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as e: self.assertEqual(sum(e.map(claim,range(50))),1)
if __name__=="__main__": unittest.main()
