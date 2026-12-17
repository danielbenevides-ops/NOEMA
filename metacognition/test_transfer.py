import unittest
from metacognition.transfer import gate, transfer, training


class TransferTests(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual(gate(7, True, 32), "sparse")
        self.assertEqual(gate(8, False, 32), "conflict")
        self.assertEqual(gate(8, True, 25), "unstable")
        self.assertEqual(gate(8, True, 26), "accept")

    def test_held_out(self):
        data = {t: training(t) for t in ("square", "xor")}
        _, classify = transfer(data, "poly")
        self.assertEqual(classify("unseen", 3712)[1], "sparse")
        data["square"].reverse()
        with self.assertRaises(ValueError):
            transfer(data, "poly")
