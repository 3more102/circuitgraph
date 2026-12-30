import unittest
import itertools
import re

import circuitgraph as cg


class TestGeneratedNetNames(unittest.TestCase):
    def test_constant_names_do_not_capture_user_nets(self):
        for fast in (False, True):
            for prefix in ('tie', 'backup'):
                with self.subTest(fast=fast, prefix=prefix):
                    n0 = prefix + ('0' if fast else '_0')
                    n1 = prefix + ('1' if fast else '_1')
                    netlist = f'''module m(a,b,y,z,lo,hi);
input a,b;
output y,z,lo,hi;
wire {n0},{n1};
buf u0({n0},a);
buf u1({n1},b);
buf u2(y,{n0});
buf u3(z,{n1});
assign lo=1'b0;
assign hi=1'b1;
endmodule'''
                    c = cg.io.verilog_to_circuit(netlist, 'm', fast=fast)
                    self.assertEqual(c.type(n0), 'buf')
                    self.assertEqual(c.type(n1), 'buf')
                    for a,b in itertools.product((False,True),repeat=2):
                        model = cg.sat.solve(c, {'a':a,'b':b})
                        self.assertEqual((model['y'],model['z'],model['lo'],model['hi']), (a,b,False,True))

    def test_input_tie_name_produces_valid_internal_identifier(self):
        for fast in (False, True):
            name = 'tie0' if fast else 'tie_0'
            netlist=f"module m({name},y); input {name}; output y; assign y=1'b0; endmodule"
            with self.subTest(fast=fast):
                c=cg.io.verilog_to_circuit(netlist,'m',fast=fast)
                self.assertEqual(c.type(name),'input')
                self.assertTrue(all(re.fullmatch(r'[a-zA-Z_][a-zA-Z0-9_]*',n) for n in c.nodes()))
                self.assertFalse(cg.sat.solve(c,{name:True})['y'])

    def test_synthesized_expression_preserves_forward_declared_net(self):
        source = '''module m(a,b,c,d,y,z);
input a,b,c,d;
output y,z;
wire and_a_b;
assign y=(a & b) | d;
assign and_a_b=c;
assign z=and_a_b;
endmodule'''
        c=cg.io.verilog_to_circuit(source,'m')
        for a,b,d,e in itertools.product((False,True),repeat=4):
            model=cg.sat.solve(c,{'a':a,'b':b,'c':d,'d':e})
            self.assertEqual((model['y'],model['z']),((a and b) or e,d))
