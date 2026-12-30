import unittest
import itertools
import circuitgraph as cg


def make_circuit(extra_a, extra_b):
    c = cg.Circuit()
    c.add("x", "input")
    c.add("qa", "buf", output=True)
    c.add("qb", "buf", output=True)
    c.add("da", "xor", fanin=["x", "qb"])
    c.add("db", "not", fanin="qa")
    for name, extras, d, q in [("a", extra_a, "da", "qa"), ("b", extra_b, "db", "qb")]:
        inputs, outputs = extras
        connections = {"D": d, "Q": q}
        for pin in inputs:
            inp = c.add(name + pin, "input")
            connections[pin] = inp
        for pin in outputs:
            out = c.add(name + pin, "buf")
            connections[pin] = out
        c.add_blackbox(cg.BlackBox(name, ["D", *inputs], ["Q", *outputs]), name, connections)
    return c


class TestSequentialUnrollPorts(unittest.TestCase):
    def test_heterogeneous_ports(self):
        for extra_a, extra_b in [
            ((["CK"], []), (["CLK", "RESET"], [])),
            ((["CK"], []), (["CK"], ["QN"])),
            ((["CK", "RESET"], ["QN"]), (["CK"], [])),
        ]:
            with self.subTest(extra_a=extra_a, extra_b=extra_b):
                c = make_circuit(extra_a, extra_b)
                cu, mapping = cg.tx.sequential_unroll(c, 3, "D", "Q", initial_values={"a": "0", "b": "1"})
                self.assertEqual(set(mapping), {"x", "qa", "qb", "a_D", "a_Q", "b_D", "b_Q"})
                self.assertEqual(cu.inputs(), set(mapping["x"]))
                for stimulus in itertools.product((False, True), repeat=3):
                    values = cg.sat.solve(cu, dict(zip(mapping["x"], stimulus)))
                    a, b = False, True
                    for t, x in enumerate(stimulus):
                        self.assertEqual(values[mapping["qa"][t]], a)
                        self.assertEqual(values[mapping["qb"][t]], b)
                        a, b = x ^ b, not a

    def test_missing_port_in_any_instance(self):
        c = cg.Circuit()
        c.add_blackbox(cg.BlackBox("valid", ["D"], ["Q"]), "a")
        c.add_blackbox(cg.BlackBox("invalid", ["wrong"], ["Q"]), "b")
        with self.assertRaisesRegex(ValueError, "d port D"):
            cg.tx.sequential_unroll(c, 2, "D", "Q")
