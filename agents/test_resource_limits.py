import unittest,sys
from resource_limits import run_bounded
class Tests(unittest.TestCase):
    def test_normal(self): self.assertEqual(run_bounded([sys.executable,"-c","print(1)"]),0)
    def test_cpu(self): self.assertLess(run_bounded([sys.executable,"-c","while True: pass"],cpu_seconds=1),0)
    def test_memory(self): self.assertNotEqual(run_bounded([sys.executable,"-c","x=bytearray(512*1024*1024)"]),0)
    def test_wall(self): self.assertEqual(run_bounded([sys.executable,"-c","import time; time.sleep(5)"],wall_seconds=.1),"timeout")
if __name__=="__main__": unittest.main()
