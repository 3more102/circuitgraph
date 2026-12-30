import unittest

import circuitgraph as cg


class TestIterativeCombDepth(unittest.TestCase):
    def test_deep_chain_both_directions(self):
        c = cg.Circuit()
        n = 1500
        c.add("g0", "input")
        for i in range(1, n):
            c.add(f"g{i}", "buf", fanin=f"g{i-1}")
        self.assertEqual(c.fanout_depth("g0"), n - 1)
        self.assertEqual(c.fanin_depth(f"g{n-1}"), n - 1)
        self.assertEqual(c.fanout_depth(["g0", "g500"]), n - 1)
        self.assertEqual(c.fanin_depth([f"g{n-1}", "g500"]), n - 1)

    def test_reconvergence_with_nested_sources(self):
        c = cg.Circuit()
        c.add("a", "input")
        c.add("b", "buf", fanin="a")
        c.add("c", "buf", fanin="b")
        c.add("d", "and", fanin=["a", "c"])
        c.add("e", "not", fanin="d")
        self.assertEqual(c.fanout_depth(["a", "c"]), 4)
        self.assertEqual(c.fanin_depth(["e", "c"]), 4)
        # Preserve the existing contract: the minimum over the visited
        # distances includes the initial nodes themselves.
        self.assertEqual(c.fanout_depth("a", maximum=False), 0)
        self.assertEqual(c.fanin_depth("e", maximum=False), 0)
        self.assertEqual(c.fanout_depth("e"), 0)
        self.assertEqual(c.fanin_depth("a"), 0)
        self.assertEqual(c.fanout_depth(iter(["a", "c"])), 4)
        self.assertEqual(c.fanin_depth(iter(["e", "c"])), 4)

    def test_disconnected_cycle_is_still_rejected(self):
        c = cg.Circuit()
        c.add("a", "input")
        c.add("b", "buf")
        c.add("d", "buf", fanin="b")
        c.connect("d", "b")
        for method in (c.fanout_depth, c.fanin_depth):
            with self.assertRaisesRegex(ValueError, "cyclic"):
                method("a")
