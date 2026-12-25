"""Scalar ANSI port declarations in the regular Verilog parser."""
import tempfile
import unittest
from pathlib import Path

from lark.exceptions import UnexpectedInput

import circuitgraph as cg
from circuitgraph.parsing.verilog import VerilogParsingError


class TestAnsiPorts(unittest.TestCase):
    def parse_halfadder(self, header, declarations=""):
        source = (
            f"module halfadder ({header});\n"
            f"{declarations}\n"
            "xor x1(sum, a, b);\n"
            "and a1(carry, a, b);\n"
            "endmodule\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "halfadder.v"
            path.write_text(source)
            c = cg.from_file(path)
        self.assertEqual(c.inputs(), {"a", "b"})
        self.assertEqual(c.outputs(), {"sum", "carry"})
        self.assertEqual(c.nodes(), {"a", "b", "sum", "carry"})
        self.assertEqual(c.type("sum"), "xor")
        self.assertEqual(c.type("carry"), "and")
        self.assertEqual(
            c.edges(),
            {("a", "sum"), ("b", "sum"), ("a", "carry"), ("b", "carry")},
        )
        return c

    def test_explicit_scalar_ansi(self):
        self.parse_halfadder("input a, input b, output sum, output carry")

    def test_inherited_scalar_ansi(self):
        self.parse_halfadder("input a, b, output sum, carry")

    def test_explicit_wire_scalar_ansi(self):
        self.parse_halfadder("input wire a, b, output wire sum, carry")

    def test_existing_non_ansi(self):
        self.parse_halfadder("a, b, sum, carry", "input a,b; output sum,carry;")

    def test_mixed_header_rejected(self):
        with self.assertRaises((VerilogParsingError, UnexpectedInput)):
            cg.io.verilog_to_circuit("module bad(a, output b); buf u(b,a); endmodule", "bad")

    def test_vector_header_remains_unsupported(self):
        with self.assertRaises(UnexpectedInput):
            cg.io.verilog_to_circuit(
                "module bad(input [3:0] a, output b); buf u(b,a); endmodule",
                "bad",
            )
