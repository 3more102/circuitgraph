import itertools
import unittest

import circuitgraph as cg


class LimitFaninParityTest(unittest.TestCase):
    def test_xnor_rewrites_preserve_truth_table(self):
        for width in range(3, 7):
            for k in range(2, width + 1):
                with self.subTest(width=width, k=k):
                    c = cg.Circuit()
                    inputs = [c.add(f'i{i}', 'input') for i in range(width)]
                    c.add('o', 'xnor', fanin=inputs, output=True)
                    out = cg.tx.limit_fanin(c, k)
                    self.assertTrue(all(len(out.fanin(n)) <= k for n in out.nodes()))
                    for bits in itertools.product((False, True), repeat=width):
                        self.assertEqual(cg.sat.solve(out, dict(zip(inputs, bits)))['o'], not bool(sum(bits) % 2))
