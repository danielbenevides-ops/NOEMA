import unittest,tempfile,os,concurrent.futures
from mailbox_queue import Mailbox
class Tests(unittest.TestCase):
    def test_redelivery(self):
        m=Mailbox(":memory:"); m.send("a","b",{"claim":"x"}); a=m.receive("b",10,0); self.assertIsNone(m.receive("b",10,1)); b=m.receive("b",10,10); self.assertEqual(a["id"],b["id"]); self.assertFalse(m.ack("b",a["id"],a["token"],11)); self.assertTrue(m.ack("b",b["id"],b["token"],11)); self.assertIsNone(m.receive("b",10,30)); m.close()
    def test_recipient(self):
        m=Mailbox(":memory:"); m.send("a","b",{}); self.assertIsNone(m.receive("c")); a=m.receive("b"); self.assertFalse(m.ack("c",a["id"],a["token"])); m.close()
    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"db"); m=Mailbox(p); m.send("a","b",{"x":1}); m.close(); m=Mailbox(p); self.assertEqual(m.receive("b")["payload"],{"x":1}); m.close()
    def test_concurrent(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"db"); m=Mailbox(p); m.send("a","b",{}); m.close()
            def get(i):
                m=Mailbox(p)
                try: return m.receive("b") is not None
                finally: m.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as e: self.assertEqual(sum(e.map(get,range(50))),1)
if __name__=="__main__": unittest.main()
