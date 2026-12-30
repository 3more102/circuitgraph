"""Failed blackbox construction must leave existing circuitry untouched."""
import unittest

import circuitgraph as cg


class TestBlackboxAdmission(unittest.TestCase):
    def test_failed_connections_rollback(self):
        for connections in [
            {"D": "a", "unknown": "a"},
            {"D": "a", "Q": "missing"},
            {"D": "a", "Q": "nonbuf"},
            {"D": "a", "Q": "driven"},
        ]:
            with self.subTest(connections=connections):
                c = cg.Circuit()
                c.add("a", "input")
                c.add("out", "buf", output=True)
                c.add("nonbuf", "and", fanin="a")
                c.add("driven", "buf", fanin="a")
                bb = cg.BlackBox("cell", ["D"], ["Q"])
                nodes = dict(c.graph.nodes(data=True))
                edges = c.edges()
                boxes = dict(c.blackboxes)
                with self.assertRaises(ValueError):
                    c.add_blackbox(bb, "inst", connections)
                self.assertEqual(dict(c.graph.nodes(data=True)), nodes)
                self.assertEqual(c.edges(), edges)
                self.assertEqual(c.blackboxes, boxes)
                c.add_blackbox(bb, "inst", {"D": "a", "Q": "out"})
                self.assertEqual(c.fanin("out"), {"inst.Q"})

    def test_pin_collision_preserves_existing_node(self):
        for pin in ("inst.D", "inst.Q"):
            with self.subTest(pin=pin):
                c = cg.Circuit()
                c.add("a", "input")
                c.add(pin, "buf", fanin="a", output=True)
                bb = cg.BlackBox("cell", ["D"], ["Q"])
                before = c.copy()
                with self.assertRaises(ValueError):
                    c.add_blackbox(bb, "inst")
                self.assertEqual(c.nodes(), before.nodes())
                self.assertEqual(c.edges(), before.edges())
                self.assertEqual(c.blackboxes, before.blackboxes)
                self.assertEqual(c.type(pin), "buf")
                self.assertTrue(c.is_output(pin))

    def test_valid_instance_and_existing_instance_unchanged(self):
        c = cg.Circuit()
        c.add("a", "input")
        c.add("out", "buf", output=True)
        bb = cg.BlackBox("cell", ["D"], ["Q"])
        c.add_blackbox(bb, "inst", {"D": "a", "Q": "out"})
        before = c.copy()
        with self.assertRaises(ValueError):
            c.add_blackbox(bb, "inst")
        self.assertEqual(c.nodes(), before.nodes())
        self.assertEqual(c.edges(), before.edges())
        self.assertEqual(c.blackboxes, before.blackboxes)
