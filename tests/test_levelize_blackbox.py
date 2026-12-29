"""Blackbox output ports are combinational startpoints."""
import unittest

import circuitgraph as cg


class TestLevelizeBlackbox(unittest.TestCase):
    def test_blackbox_startpoints(self):
        for width in (1, 2, 4, 8):
            with self.subTest(width=width):
                c = cg.Circuit()
                c.add("in0", "input")
                c.add("zero", "0")
                c.add("before", "or", fanin=["in0", "zero"])
                c.add_blackbox(
                    cg.BlackBox("opaque", inputs=["D"], outputs=[f"Q{i}" for i in range(width)]),
                    "u", {"D": "before"}
                )
                expected = {"in0": 0, "zero": 0, "before": 1, "u.D": 2}
                for i in range(width):
                    expected[f"u.Q{i}"] = 0
                    expected[c.add(f"q{i}", "buf", fanin=f"u.Q{i}")] = 1
                expected[c.add("out", "or", fanin=["before", *[f"q{i}" for i in range(width)]], output=True)] = 2
                self.assertEqual(cg.props.levelize(c), expected)
