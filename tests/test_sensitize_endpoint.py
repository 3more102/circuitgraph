import itertools
import unittest
import circuitgraph as cg

class TestSensitizeEndpoint(unittest.TestCase):
    def make(self):
        c = cg.Circuit()
        c.add('a','input')
        c.add('b','input')
        c.add('mid','and',fanin=['a','b'])
        c.add('z','not',fanin='mid',output=True)
        c.add('other','buf',fanin='b',output=True)
        return c

    def test_selected_output_itself(self):
        c=self.make()
        for bits in itertools.product([False, True], repeat=2):
            with self.subTest(bits=bits):
                m=cg.tx.sensitization_transform(c,'z','z')
                self.assertTrue(cg.sat.solve(m,assumptions=dict(zip(['a','b'],bits)))['sat'])

    def test_selected_internal_endpoint_itself(self):
        c=self.make()
        m=cg.tx.sensitization_transform(c,'mid',['mid','other'])
        for a,b in itertools.product([False, True], repeat=2):
            self.assertTrue(cg.sat.solve(m,assumptions={'a':a,'b':b})['sat'])

    def test_selected_input_itself(self):
        c=self.make()
        m=cg.tx.sensitization_transform(c,'a','a')
        for a in (False,True):
            self.assertTrue(cg.sat.solve(m,assumptions={'a':a})['sat'])

    def test_related_and_unrelated_endpoints(self):
        c=self.make()
        m=cg.tx.sensitization_transform(c,'a','z')
        for a,b in itertools.product([False, True], repeat=2):
            self.assertEqual(cg.sat.solve(m,assumptions={'a':a,'b':b})['sat'],b)
        with self.assertRaises(ValueError):
            cg.tx.sensitization_transform(c,'a','other')
