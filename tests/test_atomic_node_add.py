"""A failed node addition must not alter the existing circuit."""
import unittest

import circuitgraph as cg


class TestAtomicNodeAdd(unittest.TestCase):
    def check_rollback(self, c, **kw):
        before = c.copy()
        with self.assertRaises(ValueError):
            c.add(**kw)
        self.assertEqual(dict(c.graph.nodes(data=True)), dict(before.graph.nodes(data=True)))
        self.assertEqual(c.edges(), before.edges())

    def test_missing_endpoint_and_invalid_connection(self):
        for kwargs in ({"fanin":"missing"}, {"fanout":"missing"},
                       {"fanin":"a", "fanout":"a"}):
            with self.subTest(kwargs=kwargs):
                c=cg.Circuit()
                c.add("a","input")
                self.check_rollback(c,n="new",node_type="buf",**kwargs)
                c.add("new","buf",fanin="a")
                self.assertEqual(c.fanin("new"),{"a"})

    def test_connected_autocreation_rolls_back(self):
        c=cg.Circuit()
        c.add("a","input")
        self.check_rollback(c,n="new",node_type="and",
                            fanin=["a","new_input"],fanout=["a","new_output"],
                            add_connected_nodes=True)
        self.assertNotIn("new_input",c)
        self.assertNotIn("new_output",c)

    def test_redefinition_restores_attributes_and_edges(self):
        c=cg.Circuit()
        c.add("a","input")
        c.add("b","input")
        c.add("existing","buf",fanin="a",output=True)
        c.add("sink","buf",fanin="a")
        c.graph.nodes["existing"]["annotation"]="keep"
        self.check_rollback(c,n="existing",node_type="or", allow_redefinition=True,
                            fanin="b",fanout=["sink"],output=False)
        self.assertEqual(c.fanin("existing"),{"a"})
        self.assertTrue(c.is_output("existing"))

    def test_redefinition_and_autocreation_success(self):
        c=cg.Circuit()
        c.add("a","input")
        c.add("existing","buf",fanin="a")
        c.add("existing","or",allow_redefinition=True,fanin="new_input",
              fanout="new_output",output=True,add_connected_nodes=True)
        self.assertEqual(c.fanin("existing"),{"a","new_input"})
        self.assertEqual(c.fanout("existing"),{"new_output"})
        self.assertEqual(c.type("existing"),"or")
        self.assertTrue(c.is_output("existing"))
