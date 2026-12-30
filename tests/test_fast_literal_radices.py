import itertools
import unittest

import circuitgraph as cg


class TestFastLiteralRadices(unittest.TestCase):
    def test_known_radices_in_primitive_ports(self):
        for radix, bit, gate in itertools.product(('b', 'h', 'd'), (0, 1), ('and', 'or', 'xor')):
            with self.subTest(radix=radix, bit=bit, gate=gate):
                source = f"""module m(a,y);
input a;
output y;
{gate} g(y,a,1'{radix}{bit});
endmodule"""
                c = cg.io.verilog_to_circuit(source, 'm', fast=True)
                constants = c.fanin('y') - {'a'}
                self.assertEqual(len(constants), 1)
                self.assertEqual(c.type(constants.pop()), str(bit))
                for a in (False, True):
                    expected = {'and': a and bit, 'or': a or bit, 'xor': a ^ bit}[gate]
                    self.assertEqual(cg.sat.solve(c, {'a': a})['y'], bool(expected))

    def test_known_radices_at_blackbox_inputs(self):
        bb = cg.BlackBox('mycell', ['D'], ['Q'])
        for radix, bit in itertools.product(('b', 'h', 'd'), (0, 1)):
            with self.subTest(radix=radix, bit=bit):
                source = f"""module m(y);
output y;
mycell u(.D(1'{radix}{bit}), .Q(y));
endmodule"""
                c = cg.io.verilog_to_circuit(source, 'm', fast=True, blackboxes=[bb])
                constant = c.fanin('u.D').pop()
                self.assertEqual(c.type(constant), str(bit))
                self.assertEqual(c.fanout('u.Q'), {'y'})
