import itertools
import unittest

import circuitgraph as cg


class StripBlackboxCollisionTest(unittest.TestCase):
    def test_collisions_and_ignored_controls(self):
        rejected = controls = 0
        for prefix, mid, last in itertools.product(('a', 'r', 'm0'), ('b', 'n', 'g0'), ('c', 'q', 'y0')):
            with self.subTest(prefix=prefix, mid=mid, last=last):
                c = cg.Circuit()
                c.add('out0', 'buf', output=True)
                c.add('out1', 'buf', output=True)
                c.add_blackbox(cg.BlackBox('b0', [], [last]), prefix+'_'+mid, {last: 'out0'})
                c.add_blackbox(cg.BlackBox('b1', [], [mid+'_'+last]), prefix, {mid+'_'+last: 'out1'})
                original = c.nodes(), c.edges()
                try:
                    cg.tx.strip_blackboxes(c)
                except ValueError:
                    rejected += 1
                self.assertEqual((c.nodes(), c.edges()), original)
                ordinary = cg.tx.strip_blackboxes(c, ignore_pins=[last])
                self.assertEqual(ordinary.inputs(), {prefix+'_'+mid+'_'+last})
                self.assertEqual(ordinary.fanin('out1'), ordinary.inputs())
                self.assertEqual(ordinary.fanin('out0'), set())
                controls += 1
        print(f'{rejected}/27 collision rejections; {controls}/27 ignored-pin controls')
        self.assertEqual(rejected, 27)
