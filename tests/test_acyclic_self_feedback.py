import unittest
from itertools import product

import circuitgraph as cg


class TestAcyclicSelfFeedback(unittest.TestCase):
    def test_self_feedback_without_external_input(self):
        for kind in ("buf", "not"):
            with self.subTest(kind=kind):
                c = cg.Circuit()
                c.add("g", kind, output=True)
                c.connect("g", "g")
                ac = cg.tx.acyclic_unroll(c)
                self.assertFalse(ac.is_cyclic())
                self.assertEqual(ac.inputs(), {"c0_aux_in_g"})
                self.assertEqual(ac.outputs(), {"g"})
                for initial in (False, True):
                    self.assertEqual(cg.sat.solve(ac, {"c0_aux_in_g": initial})["g"],
                                     initial)

    def test_self_feedback_with_external_input(self):
        for kind in ("and", "or", "xor"):
            with self.subTest(kind=kind):
                c = cg.Circuit()
                c.add("a", "input")
                c.add("g", kind, fanin="a", output=True)
                c.connect("g", "g")
                before = set(c.edges())
                ac = cg.tx.acyclic_unroll(c)
                self.assertFalse(ac.is_cyclic())
                self.assertEqual(ac.inputs(), {"a", "c0_aux_in_g"})
                self.assertEqual(ac.outputs(), {"g"})
                self.assertEqual(set(c.edges()), before)
                for a, initial in product((False, True), repeat=2):
                    expected = initial
                    for _ in range(2):
                        expected = {"and": expected and a, "or": expected or a,
                                    "xor": expected ^ a}[kind]
                    result = cg.sat.solve(ac, {"a": a, "c0_aux_in_g": initial})
                    self.assertEqual(result["g"], expected)

    def test_ordinary_acyclic_control(self):
        c = cg.Circuit()
        c.add("a", "input")
        c.add("g", "not", fanin="a", output=True)
        ac = cg.tx.acyclic_unroll(c)
        self.assertEqual(ac.inputs(), {"a"})
        self.assertFalse(ac.is_cyclic())
        for a in (False, True):
            self.assertEqual(cg.sat.solve(ac, {"a": a})["g"], not a)
