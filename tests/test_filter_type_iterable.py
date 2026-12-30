import unittest

import circuitgraph as cg


class FilterTypeIterableTest(unittest.TestCase):
    def setUp(self):
        self.c = cg.Circuit()
        self.c.add("a", "input")
        self.c.add("b", "input")
        self.c.add("and0", "and", fanin=["a", "b"])
        self.c.add("or0", "or", fanin=["a", "b"])
        self.c.add("not0", "not", fanin="a")

    def test_one_pass_filters(self):
        for source in (
            iter(["and", "or"]),
            (t for t in ("and", "or")),
            map(str, ["and", "or"]),
        ):
            with self.subTest(source=source):
                self.assertEqual(self.c.filter_type(source), {"and0", "or0"})

    def test_existing_controls(self):
        for source, expected in [
            ("input", {"a", "b"}),
            (["and", "or", "and"], {"and0", "or0"}),
            (("not",), {"not0"}),
            ({"input", "or"}, {"a", "b", "or0"}),
            (iter([]), set()),
            (["xor"], set()),
        ]:
            with self.subTest(source=source):
                self.assertEqual(self.c.filter_type(source), expected)

    def test_invalid_filter_remains_error(self):
        with self.assertRaisesRegex(ValueError, "type unknown not supported"):
            self.c.filter_type(iter(["and", "unknown", "or"]))
