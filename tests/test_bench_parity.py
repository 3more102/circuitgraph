import itertools
import unittest

import circuitgraph as cg


class TestBenchParity(unittest.TestCase):
    def test_repeated_operands(self):
        for gate, args in itertools.product(
            ('XOR', 'XNOR'),
            ('a,a', 'a,a,b', 'a,b,a,b', 'a,a,a,b', 'a,b,c', 'a,a,b,b,c,c'),
        ):
            with self.subTest(gate=gate, args=args):
                c = cg.io.bench_to_circuit(
                    f'INPUT(a)\nINPUT(b)\nINPUT(c)\nOUTPUT(y)\ny = {gate}({args})', 'parity'
                )
                for a, b, d in itertools.product((False, True), repeat=3):
                    values = dict(a=a, b=b, c=d)
                    expected = (sum(values[p] for p in args.split(',')) % 2) ^ (gate == 'XNOR')
                    self.assertEqual(cg.sat.solve(c, values)['y'], bool(expected))
                self.assertEqual(c.inputs(), {'a', 'b', 'c'})

    def test_constant_export_roundtrip(self):
        c = cg.Circuit(name='constants')
        c.add('a', 'input')
        c.add('lo', '0', output=True)
        c.add('hi', '1', output=True)
        parsed = cg.io.bench_to_circuit(cg.io.circuit_to_bench(c), c.name)
        for a in (False, True):
            result = cg.sat.solve(parsed, {'a': a})
            self.assertFalse(result['lo'])
            self.assertTrue(result['hi'])

    def test_forward_operand_definition(self):
        c = cg.io.bench_to_circuit(
            'INPUT(a)\nOUTPUT(y)\ny = xor(later,later,a)\nlater = NOT(a)',
            'forward',
        )
        self.assertEqual(c.type('later'), 'not')
        self.assertEqual(c.fanin('later'), {'a'})
        for a in (False, True):
            self.assertEqual(cg.sat.solve(c, {'a': a})['y'], a)
