import unittest
import itertools
import circuitgraph as cg


class TestSatUnconstrained(unittest.TestCase):
    def test_free_nodes(self):
        for gate_type, n in itertools.product(("buf","not"), range(1,5)):
            with self.subTest(gate_type=gate_type, n=n):
                c=cg.Circuit()
                for i in range(n):
                    c.add(f"free{i}",gate_type)
                model=cg.sat.solve(c)
                self.assertEqual(set(model),c.nodes())
                for value in (False,True):
                    self.assertEqual(cg.sat.solve(c,{"free0":value})["free0"],value)
    def test_mixed_constraints(self):
        c=cg.Circuit()
        c.add("free","buf")
        c.add("a","input")
        c.add("b","not",fanin="a")
        self.assertEqual(set(cg.sat.solve(c)),c.nodes())
        self.assertFalse(cg.sat.solve(c,{"a":True,"b":True}))
