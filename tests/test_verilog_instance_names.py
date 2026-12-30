import re
import unittest

import circuitgraph as cg


class TestVerilogInstanceNames(unittest.TestCase):
    def test_primitive_instance_names_do_not_reuse_blackbox_names(self):
        for name in ('g_1','g_1_0','g_2'):
            with self.subTest(name=name):
                c=cg.Circuit(name='m')
                c.add('i','input')
                c.add('p','buf',output=True)
                c.add('g_1','not',fanin='i',output=True) if name != 'g_1' else c.add('other','not',fanin='i',output=True)
                c.add('y','not',fanin='p',output=True)
                c.add_blackbox(cg.BlackBox('mycell',['D'],['Q']),name,{'D':'i','Q':'p'})
                v=cg.io.circuit_to_verilog(c)
                insts=re.findall(r'^\s*(?:mycell|not)\s+(\w+)\s*\(',v,re.MULTILINE)
                self.assertEqual(len(insts),3)
                self.assertEqual(len(set(insts)),len(insts),v)
                self.assertIn(name,insts)
