import itertools
import unittest

import circuitgraph as cg


class TestTernaryUnknownConstant(unittest.TestCase):
    def test_unknown_constant_propagates_ternary_logic(self):
        for gate in ('and', 'nand', 'or', 'nor', 'xor', 'xnor'):
            with self.subTest(gate=gate):
                c = cg.Circuit()
                c.add('a', 'input')
                c.add('unknown', 'x', output=True)
                c.add('y', gate, fanin=['unknown', 'a'], output=True)
                tc, mapping = cg.tx.ternary(c)
                self.assertEqual(c.type('unknown'), 'x')
                self.assertTrue(tc.is_output(mapping['unknown']))
                for a, ax in itertools.product((False, True), repeat=2):
                    result = cg.sat.solve(tc, {'a': a, mapping['a']: ax})
                    self.assertTrue(result[mapping['unknown']])
                    if ax:
                        expected = None
                    elif gate in ('and', 'nand') and not a:
                        expected = gate == 'nand'
                    elif gate in ('or', 'nor') and a:
                        expected = gate == 'or'
                    else:
                        expected = None
                    self.assertEqual(result[mapping['y']], expected is None)
                    if expected is not None:
                        self.assertEqual(result['y'], expected)

    def test_verilog_unknown_and_known_constants(self):
        c = cg.io.verilog_to_circuit(
            "module m(y,z,k); output y,z,k; assign y=1'bx; assign z=1'b0; assign k=1'b1; endmodule",
            'm',
        )
        tc, mapping = cg.tx.ternary(c)
        result = cg.sat.solve(tc)
        self.assertTrue(result[mapping['y']])
        self.assertFalse(result[mapping['z']])
        self.assertFalse(result[mapping['k']])
        self.assertFalse(result['z'])
        self.assertTrue(result['k'])

    def test_input_output_flag(self):
        c = cg.Circuit()
        c.add('a', 'input', output=True)
        tc, mapping = cg.tx.ternary(c)
        self.assertTrue(tc.is_output(mapping['a']))
        self.assertTrue(tc.is_output('a'))
