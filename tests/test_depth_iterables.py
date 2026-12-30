"""Combinational depth accepts one-shot node iterables."""
import unittest

import circuitgraph as cg


class OneShot:
    def __init__(self, nodes):
        self.nodes = iter(nodes)

    def __iter__(self):
        return self.nodes


class TestDepthIterables(unittest.TestCase):
    def test_chain(self):
        c = cg.Circuit()
        for i in range(12):
            c.add(f"n{i}", "input" if i == 0 else "buf",
                  fanin=[] if i == 0 else [f"n{i-1}"])
        for method, nodes, expected in (
            (c.fanout_depth, ["n0", "n6"], 11),
            (c.fanin_depth, ["n5", "n11"], 11),
            (c.fanout_depth, ["n8", "n10"], 3),
            (c.fanin_depth, ["n3", "n4"], 4),
        ):
            for make in (list, tuple, set, iter, OneShot):
                with self.subTest(method=method.__name__, nodes=nodes, make=make):
                    self.assertEqual(method(make(nodes)), expected)

    def test_branch_and_reconvergence(self):
        c = cg.Circuit()
        c.add("a", "input")
        c.add("b", "input")
        c.add("c", "and", fanin=["a", "b"])
        c.add("d", "buf", fanin=["c"])
        c.add("e", "or", fanin=["a", "d"])
        for method, nodes, expected in (
            (c.fanout_depth, ["a"], 3),
            (c.fanin_depth, ["e"], 3),
            (c.fanout_depth, ["b", "c"], 3),
            (c.fanin_depth, ["d", "e"], 3),
        ):
            for make in (list, tuple, set, iter, OneShot):
                with self.subTest(method=method.__name__, make=make, nodes=nodes):
                    self.assertEqual(method(make(nodes)), expected)
                    # Retain the existing minimum-depth semantics for one-shot arguments.
                    self.assertEqual(method(make(nodes), maximum=False),
                                     method(nodes, maximum=False))

    def test_cycle_rejected(self):
        c = cg.Circuit()
        c.add("a", "buf")
        c.add("b", "buf", fanin=["a"])
        c.connect("b", "a")
        for method in (c.fanin_depth, c.fanout_depth):
            with self.assertRaisesRegex(ValueError, "cyclic"):
                method(iter(["a"]))
