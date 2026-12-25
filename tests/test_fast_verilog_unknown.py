"""Regressions for unknown one-bit literals in the fast Verilog reader."""
import unittest

import circuitgraph as cg


class TestFastVerilogUnknown(unittest.TestCase):
    def test_unknown_literal_contexts(self):
        netlist = """module unknowns(a, from_assign, from_gate, from_box);
        input a;
        output from_assign, from_gate, from_box;
        assign from_assign = 1'bx;
        and g0(from_gate, a, 1'hx);
        ff b0(.D(1'bx), .Q(from_box));
        endmodule
        """
        boxes = [cg.BlackBox("ff", ["D"], ["Q"])]
        for fast in (False, True):
            with self.subTest(fast=fast):
                parsed = cg.io.verilog_to_circuit(
                    netlist, "unknowns", blackboxes=boxes, fast=fast
                )
                unknown = parsed.filter_type("x")
                self.assertEqual(len(unknown), 1)
                self.assertSetEqual(parsed.fanin("from_assign"), unknown)
                self.assertSetEqual(parsed.fanin("from_gate"), unknown | {"a"})
                self.assertSetEqual(parsed.fanin("b0.D"), unknown)
                self.assertSetEqual(parsed.fanin("from_box"), {"b0.Q"})
                # The public writer should emit a valid known graph node, not
                # an untyped node named after the literal text.
                roundtrip = cg.io.verilog_to_circuit(
                    cg.io.circuit_to_verilog(parsed),
                    "unknowns",
                    blackboxes=boxes,
                    fast=fast,
                )
                roundtrip_unknown = roundtrip.filter_type("x")
                self.assertEqual(len(roundtrip_unknown), 1)
                self.assertSetEqual(roundtrip.outputs(), parsed.outputs())
                for node in ("from_assign", "from_gate", "b0.D"):
                    self.assertTrue(roundtrip_unknown <= roundtrip.transitive_fanin(node))

    def test_unknown_does_not_replace_user_net(self):
        netlist = """module unknowns(tiex, y, tiex_0);
        input tiex;
        output y, tiex_0;
        buf g1(tiex_0, tiex);
        and g0(y, tiex_0, 1'bx);
        endmodule
        """
        parsed = cg.io.verilog_to_circuit(netlist, "unknowns", fast=True)
        unknown = parsed.filter_type("x")
        self.assertEqual(len(unknown), 1)
        self.assertEqual(parsed.type("tiex"), "input")
        self.assertEqual(parsed.type("tiex_0"), "buf")
        self.assertSetEqual(parsed.fanin("y"), unknown | {"tiex_0"})

    def test_no_unknown_node_when_unused(self):
        netlist = """module known(a, y);
        input a;
        output y;
        and g0(y, a, 1'b1);
        endmodule
        """
        parsed = cg.io.verilog_to_circuit(netlist, "known", fast=True)
        self.assertSetEqual(parsed.filter_type("x"), set())
        self.assertEqual(len(parsed.filter_type("1")), 1)
