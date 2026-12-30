"""Regression for parent port output flags during blackbox replacement."""
import unittest

import circuitgraph as cg


class TestFillBlackboxOutputs(unittest.TestCase):
    def test_parent_output_flags(self):
        for mask in range(8):
            with self.subTest(mask=mask):
                c = cg.Circuit()
                c.add("a", "input")
                c.add("b", "input")
                c.add("out", "buf", output=True)
                bb = cg.BlackBox("cell", ["i", "j"], ["o"])
                c.add_blackbox(bb, "inst", {"i": "a", "j": "b", "o": "out"})
                ports = ["i", "j", "o"]
                marked = {p for bit, p in enumerate(ports) if mask & (1 << bit)}
                for p in marked:
                    c.set_output(f"inst.{p}")
                replacement = cg.Circuit()
                replacement.add("i", "input")
                replacement.add("j", "input")
                replacement.add("o", "xor", fanin=["i", "j"], output=True)
                c.fill_blackbox("inst", replacement)
                self.assertEqual(c.outputs(), {"out"} | {f"inst_{p}" for p in marked})
                self.assertEqual(c.inputs(), {"a", "b"})
                self.assertEqual(c.fanin("inst_o"), {"inst_i", "inst_j"})
                self.assertEqual(replacement.outputs(), {"o"})
