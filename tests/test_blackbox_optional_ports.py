import unittest
import circuitgraph as cg


class TestOptionalBlackboxPorts(unittest.TestCase):
    def test_source_only(self):
        bb = cg.BlackBox("source", outputs=["Y"])
        c = cg.Circuit()
        c.add("out", "buf", output=True)
        c.add_blackbox(bb, "inst", {"Y": "out"})
        self.assertEqual(bb.inputs(), set())
        self.assertEqual(bb.outputs(), {"Y"})
        self.assertEqual(c.type("inst.Y"), "bb_output")
        self.assertEqual(c.fanin("out"), {"inst.Y"})

    def test_sink_only(self):
        bb = cg.BlackBox("sink", inputs=["A"])
        c = cg.Circuit()
        c.add("in", "input")
        c.add_blackbox(bb, "inst", {"A": "in"})
        self.assertEqual(bb.outputs(), set())
        self.assertEqual(c.type("inst.A"), "bb_input")
        self.assertEqual(c.fanout("in"), {"inst.A"})

    def test_portless(self):
        a = cg.BlackBox("empty")
        b = cg.BlackBox("second", [], [])
        c = cg.Circuit()
        c.add_blackbox(a, "a")
        c.add_blackbox(b, "b")
        self.assertEqual(c.blackboxes, {"a": a, "b": b})
        self.assertEqual(c.nodes(), set())
        self.assertEqual(a.io(), set())
        self.assertEqual(b.io(), set())
        self.assertIsNot(a.inputs(), b.inputs())
        self.assertIsNot(a.outputs(), b.outputs())

    def test_explicit_iterables(self):
        a = cg.BlackBox("test", (x for x in ["A", "B"]), ("Y",))
        self.assertEqual(a.inputs(), {"A", "B"})
        self.assertEqual(a.outputs(), {"Y"})
