import unittest
import circuitgraph as cg

class TestAverageSensitivitySelection(unittest.TestCase):
    def setUp(self):
        self.c=cg.Circuit()
        self.c.add("a","input")
        self.c.add("b","input")
        self.c.add("g","and",fanin=["a","b"],output=True)
        self.c.add("h","xor",fanin=["a","b"],output=True)

    def test_one_node_selection(self):
        for selection in (["g"], ("g",), {"g"}, iter(["g"]), ["g","g"]):
            with self.subTest(selection=selection):
                self.assertEqual(cg.props.avg_sensitivity(self.c, selection, approx=False), {"g":1.0})

    def test_scalar_and_multiple(self):
        self.assertEqual(cg.props.avg_sensitivity(self.c, "g", approx=False),1.)
        self.assertEqual(cg.props.avg_sensitivity(self.c, ["g","h"], approx=False),{"g":1.,"h":2.})

    def test_empty(self):
        self.assertEqual(cg.props.avg_sensitivity(self.c, [], approx=False),{})
