import unittest

from awareness.calibration import Calibration


class CalibrationTests(unittest.TestCase):
    def test_smoothing_and_isolation(self):
        model = Calibration()
        self.assertEqual(model.predict("ação"), 0.5)
        model.update("ação", True)
        self.assertAlmostEqual(model.predict("ação"), 2 / 3)
        model.update("other", False)
        self.assertAlmostEqual(model.predict("other"), 1 / 3)
        self.assertAlmostEqual(model.predict("ação"), 2 / 3)

    def test_drift_replaces_old_evidence(self):
        model = Calibration(window=4)
        for _ in range(100):
            model.update("task", True)
        self.assertAlmostEqual(model.predict("task"), 5 / 6)
        for _ in range(4):
            previous = model.predict("task")
            model.update("task", False)
            self.assertLess(model.predict("task"), previous)
        self.assertAlmostEqual(model.predict("task"), 1 / 6)

    def test_evict_by_update_not_prediction(self):
        model = Calibration(capacity=2)
        model.update("a", True)
        model.update("b", False)
        model.update("a", True)
        model.predict("b")
        model.predict("unused")
        model.update("c", False)
        self.assertEqual(model.predict("b"), 0.5)
        self.assertEqual(model.predict("a"), 0.75)
        self.assertLess(model.predict("c"), 0.5)

    def test_forget_is_selective_and_idempotent(self):
        model = Calibration()
        model.update("a", False)
        model.update("b", True)
        model.forget("a")
        model.forget("a")
        self.assertEqual(model.predict("a"), 0.5)
        self.assertGreater(model.predict("b"), 0.5)

    def test_invalid_updates_do_not_remove_evidence(self):
        model = Calibration(capacity=1)
        model.update("a", True)
        for value in (0, 1, "false", None, float("nan")):
            with self.assertRaises(TypeError):
                model.update("b", value)
        for context, error in ((None, TypeError), (" ", ValueError), ("", ValueError)):
            with self.assertRaises(error):
                model.update(context, False)
            with self.assertRaises(error):
                model.predict(context)
            with self.assertRaises(error):
                model.forget(context)
        self.assertAlmostEqual(model.predict("a"), 2 / 3)

    def test_reject_invalid_limits(self):
        for name in ("capacity", "window"):
            for value, error in ((0, ValueError), (-1, ValueError),
                                 (1.5, TypeError), (True, TypeError)):
                with self.assertRaises(error):
                    Calibration(**{name: value})


if __name__ == "__main__":
    unittest.main()
