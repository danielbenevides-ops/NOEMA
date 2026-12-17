import json
import unittest
from pathlib import Path

from reproduce.genesis import parse


class ReplayTest(unittest.TestCase):
    def test_archive(self):
        lines = Path(__file__).with_name("genesis.jsonl").read_text().splitlines()
        runs = [json.loads(line) for line in lines[1:-1]]
        self.assertCountEqual([(r["trial"], r["variant"]) for r in runs],
                              [(i, v) for i in range(7) for v in ("baseline", "native")])
        for run in runs:
            scores, _ = parse(run["raw"])
            self.assertEqual([s[-1] for s in scores], [4144, 17248, 8512, 13664, 15344])
            self.assertTrue(all(s[2:4] == (512, 256) for s in scores))

    def test_invalid(self):
        raw = "".join(f"{i} initial 330 final 512 heldout 256/256 candidates 112 seconds 0.1\n"
                      for i in range(1, 6))
        for bad in [raw.split("\n", 1)[1], raw + raw, raw.replace("112", "113"),
                    raw.replace("0.1", "nan"), raw.replace("256/", "257/")]:
            with self.assertRaises(ValueError):
                parse(bad)

    def test_stop_conditions(self):
        def rows(start, end, count):
            return "".join(
                f"{i} initial {start} final {end} heldout 200/256 candidates {count} seconds 0.1\n"
                for i in range(1, 6)
            )

        for args in [(330, 511, 112), (330, 512, 0), (512, 512, 112)]:
            with self.assertRaises(ValueError):
                parse(rows(*args))
        for args in [(512, 512, 0), (330, 511, 224000), (330, 512, 224000)]:
            self.assertEqual(len(parse(rows(*args))[0]), 5)
