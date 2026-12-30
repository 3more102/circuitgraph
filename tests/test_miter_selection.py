import unittest
import circuitgraph as cg

class TestMiterSelection(unittest.TestCase):
    def make(self, output='z'):
        c = cg.Circuit()
        c.add('a', 'input')
        c.add('b', 'input')
        c.add(output, 'xor', fanin=['a','b'], output=True)
        return c

    def test_explicit_empty_startpoints(self):
        c = self.make()
        m = cg.tx.miter(c, startpoints=set())
        self.assertEqual(m.inputs(), {'c0_a','c0_b','c1_a','c1_b'})
        self.assertTrue(cg.sat.solve(m, assumptions={'sat':True}))

    def test_untied_inputs_are_inputs(self):
        m = cg.tx.miter(self.make(), startpoints={'a'})
        self.assertEqual(m.inputs(), {'a','c0_b','c1_b'})
        cg.utils.lint(m)

    def test_disjoint_outputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            cg.tx.miter(self.make('left'), self.make('right'))

    def test_explicit_empty_endpoints_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            cg.tx.miter(self.make(), endpoints=set())

    def test_default_equivalence(self):
        m = cg.tx.miter(self.make())
        self.assertEqual(m.inputs(), {'a','b'})
        self.assertFalse(cg.sat.solve(m, assumptions={'sat':True}))
