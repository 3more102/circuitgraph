import unittest

import circuitgraph as cg


def design():
    parent = cg.Circuit("parent")
    parent.add("a", "input")
    parent.add("sink", "buf", output=True)
    parent.add("used", "buf", fanin="a")
    parent.graph.graph["parent_only"] = 17
    parent.graph.graph["common"] = "parent"
    child = cg.Circuit("child")
    child.add("in", "input")
    child.add("out", "buf", fanin="in", output=True)
    child.add_blackbox(cg.BlackBox("bb", ["i"], ["o"]), "nested")
    child.graph.graph["child_only"] = 42
    child.graph.graph["common"] = "child"
    return parent, child


def snapshot(c):
    return (dict(c.graph.graph), dict(c.graph.nodes(data=True)),
            set(c.graph.edges), dict(c.blackboxes))


class TestSubcircuitAdmission(unittest.TestCase):
    def test_rejected_connection_leaves_graph_and_blackboxes_unchanged(self):
        for connections, strip in [
            ({"in": "missing"}, True),
            ({"in": "a", "out": "missing"}, True),
            ({"in": "a", "out": "a"}, True),
            ({"in": "a", "out": "used"}, True),
            ({"in": "a"}, False),
        ]:
            with self.subTest(connections=connections, strip=strip):
                parent, child = design()
                before = snapshot(parent)
                graph = parent.graph
                bbs = parent.blackboxes
                child_before = snapshot(child)
                with self.assertRaises(ValueError):
                    parent.add_subcircuit(child, "u", connections, strip_io=strip)
                self.assertEqual(snapshot(parent), before)
                self.assertEqual(snapshot(child), child_before)
                self.assertIs(parent.graph, graph)
                self.assertIs(parent.blackboxes, bbs)
                # A corrected retry with the same instance name must work.
                parent.add_subcircuit(child, "u", {"in": "a", "out": "sink"})
                self.assertIn(("a", "u_in"), parent.edges())
                self.assertIn(("u_out", "sink"), parent.edges())
                self.assertIn("u_nested", parent.blackboxes)

    def test_success_retains_existing_behavior(self):
        parent, child = design()
        before = snapshot(child)
        parent.add_subcircuit(child, "u", {"in": "a", "out": "sink"})
        self.assertEqual(parent.type("u_in"), "buf")
        self.assertFalse(parent.is_output("u_out"))
        self.assertEqual(parent.graph.graph["common"], "child")
        self.assertEqual(parent.graph.graph["parent_only"], 17)
        self.assertEqual(parent.graph.graph["child_only"], 42)
        self.assertEqual(snapshot(child), before)


if __name__ == "__main__":
    unittest.main()
