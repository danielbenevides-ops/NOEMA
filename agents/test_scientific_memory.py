import unittest,tempfile,os,concurrent.futures
from scientific_memory import ScientificMemory
class Tests(unittest.TestCase):
    def test_restart_and_refutation(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"db"); m=ScientificMemory(p)
            a=m.add("a","run1","reproduced"); b=m.add("b","run2","reproduced",[a]); m.close()
            m=ScientificMemory(p); self.assertTrue(m.usable(b)); m.add("counterexample","run3","refuted",[a]); self.assertFalse(m.usable(a)); self.assertFalse(m.usable(b)); m.close()
    def test_hypothesis(self):
        m=ScientificMemory(":memory:"); a=m.add("a","run1","hypothesis"); b=m.add("b","run2","reproduced",[a]); self.assertFalse(m.usable(b))
        with self.assertRaises(ValueError): m.add("c","run3","reported",["missing"])
        m.close()
    def test_concurrent(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"db"); ScientificMemory(p).close()
            def add(i):
                m=ScientificMemory(p)
                try: return m.add("claim"+str(i%5),"source","reported")
                finally: m.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as e: self.assertEqual(len(set(e.map(add,range(50)))),5)
            m=ScientificMemory(p); self.assertEqual(len(m.load().records),5); m.close()
if __name__=="__main__": unittest.main()
