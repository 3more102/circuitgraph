import unittest

import circuitgraph as cg


def chain(depth):
    c = cg.Circuit()
    previous = c.add("data", "input")
    for i in range(depth):
        previous = c.add(f"g{i}", "buf", fanin=previous, output=i == depth-1)
    return c


class TestRegisterControlMapping(unittest.TestCase):
    def test_custom_clock_and_reset(self):
        for present in False, True:
            with self.subTest(existing=present):
                c = chain(6)
                if present:
                    c.add("sys_clk", "input")
                    c.add("sys_reset", "input")
                ff = cg.BlackBox("custom_ff", ["D", "CK", "RN"], ["Q"])
                reg = cg.tx.insert_registers(c, 2, ff=ff, d_port="D", q_port="Q",
                                             other_flop_io={"sys_clk": "CK", "sys_reset": "RN"})
                self.assertEqual(len(reg.blackboxes), 2)
                for instance in reg.blackboxes:
                    self.assertEqual(reg.fanin(f"{instance}.CK"), {"sys_clk"})
                    self.assertEqual(reg.fanin(f"{instance}.RN"), {"sys_reset"})
                self.assertIn("sys_clk", reg.inputs())
                self.assertIn("sys_reset", reg.inputs())
                self.assertNotIn("CK", reg.inputs())
                self.assertNotIn("RN", reg.inputs())
                self.assertEqual("sys_clk" in c, present)

    def test_default_clock_mapping(self):
        c = chain(4)
        reg = cg.tx.insert_registers(c, 1)
        self.assertEqual(len(reg.blackboxes), 1)
        self.assertEqual(reg.fanin("ff_g1.clk"), {"clk"})
        self.assertNotIn("clk", c)
