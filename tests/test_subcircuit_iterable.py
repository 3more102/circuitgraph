import unittest
import circuitgraph as cg

class TestSubcircuitIterable(unittest.TestCase):
    def setUp(self):
        self.c = cg.Circuit()
        self.c.add("a", "input")
        self.c.add("b", "input")
        self.c.add("g", "and", fanin=["a", "b"])
        self.c.add("out", "not", fanin=["g"], output=True)

    def test_iterator_preserves_edges(self):
        for modify in [False, True]:
            with self.subTest(modify=modify):
                result = cg.tx.subcircuit(self.c, iter(["a", "g", "out"]), modify)
                self.assertEqual(result.edges(), {("a","g"),("g","out")})
                self.assertEqual(result.nodes(), {"a","g","out"})
                self.assertEqual(result.type("g"), "and")

    def test_duplicate_names(self):
        result = cg.tx.subcircuit(self.c, ["a","a","g","out","g"])
        self.assertEqual(result.edges(), {("a","g"),("g","out")})

    def test_modified_io_and_original(self):
        result = cg.tx.subcircuit(self.c, iter(["g", "out"]), True)
        self.assertEqual(result.inputs(), {"g"})
        self.assertEqual(result.outputs(), {"out"})
        self.assertEqual(self.c.type("g"), "and")
        self.assertEqual(self.c.edges(), {("a","g"),("b","g"),("g","out")})
