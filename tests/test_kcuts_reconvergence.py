import unittest
import circuitgraph as cg


class TestDistinctKCuts(unittest.TestCase):
    def test_reconvergent_cut_sets_are_unique(self):
        c = cg.Circuit()
        c.add("a", "input")
        c.add("b", "buf", fanin="a")
        c.add("c", "buf", fanin="b")
        c.add("d", "and", fanin=["b", "c"])
        cuts = c.kcuts("d", 2)
        expected = {frozenset(s) for s in [
            {"d"}, {"a"}, {"b"}, {"a", "b"}, {"a", "c"}, {"b", "c"}
        ]}
        self.assertEqual({frozenset(s) for s in cuts}, expected)
        self.assertEqual(len(cuts), len(expected))
        self.assertTrue(all(isinstance(s, set) for s in cuts))

    def test_shared_memo_and_width_controls(self):
        c = cg.Circuit()
        c.add("a", "input")
        c.add("b", "not", fanin="a")
        c.add("c", "not", fanin="b")
        c.add("d", "and", fanin=["b", "c"])
        for k in (1, 2, 3):
            with self.subTest(k=k):
                computed = {}
                cuts = c.kcuts("d", k, computed)
                self.assertEqual(len(cuts), len(set(map(frozenset, cuts))))
                self.assertTrue(all(len(s) <= k for s in cuts))
                self.assertIs(cuts, c.kcuts("d", k, computed))
                self.assertEqual(c.kcuts("a", k, computed), [{"a"}])

    def test_unreconvergent_control(self):
        c = cg.Circuit()
        c.add("a", "input")
        c.add("b", "input")
        c.add("out", "xor", fanin=["a", "b"])
        self.assertEqual(c.kcuts("out", 1), [{"out"}])
        self.assertEqual(c.kcuts("out", 2), [{"a", "b"}, {"out"}])
