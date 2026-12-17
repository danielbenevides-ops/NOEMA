import unittest
from types import SimpleNamespace
from awareness.controller import Controller


class TestController(unittest.TestCase):
    def setUp(self):
        self.c = Controller()

    def test_feedback(self):
        d = self.c.choose('x', {'a': 1})
        with self.assertRaises(RuntimeError):
            self.c.choose('x', {'a': 1})
        with self.assertRaises(TypeError):
            self.c.resolve(d, 1)
        self.c.resolve(d, True)
        with self.assertRaises(ValueError):
            self.c.resolve(d, True)
        self.assertEqual(self.c.choose('x', {'a': 1}).confidence, 2/3)

    def test_stop_and_forget(self):
        for _ in range(2):
            self.c.resolve(self.c.choose('x', {'a': 1}), False)
        d = self.c.choose('x', {'a': 1})
        self.assertTrue(d.review)
        with self.assertRaises(ValueError):
            self.c.resolve(d, True)
        self.c.forget('x')
        with self.assertRaises(ValueError):
            self.c.resolve(d, False)
        self.assertEqual(self.c.choose('x', {'a': 1}).confidence, .5)

    def test_context(self):
        self.c.resolve(self.c.choose('x', {'a': 1}), False)
        self.assertEqual(self.c.choose('y', {'a': 1}).confidence, .5)

    def test_focus(self):
        a = SimpleNamespace(propose=lambda d,n: ['a','b','c','d'])
        self.c.resolve(self.c.propose(a,None,0,'s'),False)
        d = self.c.propose(a,None,1,'s')
        self.assertEqual((d.focus, d.action), (('a','b','c'),'b'))

    def test_forget_after_eviction(self):
        self.c.resolve(self.c.choose('x', {'a': 1}), True)
        for i in range(66):
            self.c.resolve(self.c.choose('y', {'a': 1}),True)
        self.c.forget('x')
        self.assertEqual(self.c.choose('x', {'a': 1}).confidence, .5)

    def test_independent_review_recovers(self):
        for i in range(2):
            self.c.resolve(self.c.choose('x', {'a': 1}), False)
        d = self.c.choose('x', {'a': 1})
        self.assertTrue(d.review)
        self.c.resolve(d, True, reviewed=True)
        self.assertFalse(self.c.choose('x', {'a': 1}).review)

    def test_flag_changes_choice(self):
        for y in [True] * 8 + [False] * 2:
            self.c.resolve(self.c.choose('x', {'a':1}), y)
        for y in [True, True, True, False]:
            self.c.resolve(self.c.choose('x', {'b':1}), y)
        d = self.c.choose('x', {'a':1, 'b':.9})
        self.assertEqual(d.flagged, ('a',))
        self.assertEqual(d.action,'b')
