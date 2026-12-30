import unittest

import circuitgraph as cg


class TestLintPinDirection(unittest.TestCase):
    def valid(self):
        c = cg.Circuit()
        c.add('a', 'input')
        c.add('unknown', 'x', output=True)
        c.add('y', 'buf', output=True)
        c.add('z', 'and', fanin='a', output=True)
        c.add_blackbox(cg.BlackBox('ff', ['D'], ['Q']), 'inst',
                       {'D': 'a', 'Q': 'y'})
        return c

    def test_external_graph_invalid_direction(self):
        for source, target, error in (
            ('a', 'unknown', "'x' node 'unknown' has fanin"),
            ('a', 'inst.Q', "'bb_output' node 'inst.Q' has fanin"),
            ('inst.D', 'z', "'bb_input' node 'inst.D' has fanout"),
        ):
            for fail_fast in (True, False):
                with self.subTest(source=source, target=target, fail_fast=fail_fast):
                    c = self.valid()
                    c.graph.add_edge(source, target)
                    with self.assertRaisesRegex(ValueError, error):
                        cg.lint(c, fail_fast=fail_fast)

    def test_valid_blackbox_and_unknown(self):
        for fail_fast in (True, False):
            cg.lint(self.valid(), fail_fast=fail_fast)
