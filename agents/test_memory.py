import unittest
from memory import Memory
class Tests(unittest.TestCase):
    def test_dedup(self):
        m=Memory(); self.assertEqual(m.add("x","pr1","reported"),m.add("x","pr1","reported")); self.assertEqual(len(m.records),1)
    def test_report_not_verified(self):
        m=Memory(); self.assertFalse(m.usable(m.add("x","pr1","reported")))
    def test_refutation_propagates(self):
        m=Memory(); a=m.add("x","pr1","reproduced"); b=m.add("y","pr2","reproduced",[a]); self.assertTrue(m.usable(b)); m.add("counterexample","pr3","refuted",[a]); self.assertFalse(m.usable(b))
    def test_unknown_parent(self):
        with self.assertRaises(ValueError): Memory().add("x","pr1","reported",["missing"])
    def test_export(self):
        m=Memory(); m.add("x","pr1","reported"); self.assertEqual(m.export(),m.export())
if __name__=="__main__": unittest.main()
